# Mini projekat 3: testiran i obezbijeđen API

FastAPI servis za obračun cijene hotelskih rezervacija. Projekat nadograđuje servis iz
nedjelje 5/6 (`POST /cijena`, `GET /health` – oba endpointa su zadržana sa istim ugovorom)
i koristi cjenovnik iz Mini projekta 1 (single 40 €, double 65 €, suite 120 €, 10 % popusta
za 7 i više noći).

## Endpointi

| Metod | Putanja                | Opis                                                                    |
|-------|------------------------|-------------------------------------------------------------------------|
| GET   | `/health`              | provjera da li servis radi                                              |
| POST  | `/cijena`              | iznos za zadati broj noći, cijenu po noći i opcioni popust (0–1)        |
| GET   | `/sobe`                | tipovi soba sa cijenom po noći i kapacitetom                            |
| POST  | `/rezervacije/obracun` | validira rezervaciju i računa broj noći, popust i ukupan iznos          |

`/sobe` i `/rezervacije/obracun` koriste isti cjenovnik, a `/cijena` i `/rezervacije/obracun`
istu funkciju za obračun iznosa (`src/rezervacije_api/cjenovnik.py`).

### Pravila validacije

- `/cijena`: `noci` cijeli broj 1–30, `cijena_noci` > 0 i ≤ 10 000, `popust` 0–1.
- `/rezervacije/obracun`: `gost` 1–100 znakova bez kontrolnih znakova (razmaci na krajevima se
  uklanjaju), `tip_sobe` ∈ {single, double, suite}, datumi u formatu `YYYY-MM-DD`,
  `datum_do` poslije `datum_od`, najviše 30 noći, `broj_gostiju` ≥ 1 i ne veći od kapaciteta sobe.
- Numerička polja su stroga: `"3"` ili `true` se ne prihvataju kao broj; `NaN`/`Infinity` se odbijaju.
- Nepoznata polja u tijelu zahtjeva se odbijaju.

Neispravan unos vraća **422** u obliku:

```json
{"detail": "Neispravan unos", "greske": [{"polje": "noci", "poruka": "Input should be greater than or equal to 1"}]}
```

Nepostojeća putanja vraća 404, pogrešan HTTP metod 405.

## Struktura

```
mini_projekat_3/
  src/rezervacije_api/
    cjenovnik.py   tipovi soba, cijene, kapacitet, obračun iznosa (čiste funkcije)
    modeli.py      Pydantic modeli ulaza/izlaza i validacija
    main.py        FastAPI aplikacija i endpointi
  tests/
    conftest.py    fixture-i: TestClient i ispravna rezervacija
    test_api.py    testovi API-ja
  pyproject.toml   konfiguracija ruff, mypy i pytest
  requirements.txt / requirements-dev.txt
../.github/workflows/ci.yml   CI (u korijenu repozitorijuma, radi u ovom direktorijumu)
```

## Instalacija

```bash
cd mini_projekat_3
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt   # samo za pokretanje API-ja dovoljan je requirements.txt
```

## Pokretanje API-ja

```bash
uvicorn rezervacije_api.main:app --app-dir src --reload
```

Dokumentacija: http://127.0.0.1:8000/docs

## Primjeri zahtjeva

```bash
curl http://127.0.0.1:8000/health
# {"status":"ok"}

curl http://127.0.0.1:8000/sobe
# [{"tip":"single","cijena_po_noci":40.0,"kapacitet":1}, ...]

curl -X POST http://127.0.0.1:8000/cijena \
  -H "Content-Type: application/json" \
  -d '{"noci": 3, "cijena_noci": 80}'
# {"iznos":240.0}

curl -X POST http://127.0.0.1:8000/rezervacije/obracun \
  -H "Content-Type: application/json" \
  -d '{"gost": "Ana Anić", "tip_sobe": "suite", "datum_od": "2026-07-01", "datum_do": "2026-07-08", "broj_gostiju": 3}'
# {"gost":"Ana Anić","tip_sobe":"suite","broj_noci":7,"cijena_po_noci":120.0,"popust":0.1,"iznos":756.0}

curl -X POST http://127.0.0.1:8000/rezervacije/obracun \
  -H "Content-Type: application/json" \
  -d '{"gost": "Ana", "tip_sobe": "single", "datum_od": "2026-07-05", "datum_do": "2026-07-01", "broj_gostiju": 2}'
# 422 {"detail":"Neispravan unos","greske":[{"polje":"body","poruka":"datum_do mora biti poslije datum_od"}]}
```

## Testovi i provjere kvaliteta

```bash
pytest              # 39 testova (13 test funkcija, većina parametrizovana)
ruff check .        # stil, importi, česte greške i bezbjednosna pravila (S)
mypy src/           # strogi režim (strict = true) uz pydantic plugin
bandit -r src/      # statička bezbjednosna analiza
pip-audit -r requirements-dev.txt   # poznate ranjivosti u zavisnostima
```

Testovi koriste `fastapi.testclient.TestClient`, ne pokreću server i ne zavise od interneta.
Obuhvataju ispravne zahtjeve, neispravne ulaze, granične slučajeve (1 i 30 noći, 6/7 noći za
popust, popust 0 i 1, maks. cijena), HTTP statuse (200, 404, 422) i tačnu strukturu i vrijednosti
JSON odgovora. Fixture-i `klijent` i `rezervacija` uklanjaju ponavljanje.

**CI** (`.github/workflows/ci.yml`) se pokreće na svaki `push` i `pull_request`: instalira
Python 3.12 i zavisnosti, pa pokreće `ruff check .`, `mypy src/`, `pytest`, `bandit -r src/` i
`pip-audit`. Workflow ima samo `contents: read` dozvolu.

## Bezbjednosni rizici i mjere

| # | Rizik | Mjera |
|---|-------|-------|
| 1 | **Neispravan ili zlonamjeran unos** (negativni/ogromni iznosi, `NaN`, nepostojeći datumi, predugački stringovi) koji daje pogrešne obračune ili ruši servis | Svi ulazi idu kroz Pydantic modele sa granicama (`ge`/`le`/`gt`, `max_length`), strogim numeričkim tipovima, `allow_inf_nan=False` i poslovnim pravilima (datumi, maks. noći, kapacitet); svaki prekršaj daje 422 sa jasnom porukom |
| 2 | **Mass assignment** – klijent šalje dodatna polja (npr. `"popust": 1` ili `"admin": true` tamo gdje ne pripadaju) | `extra="forbid"` – nepoznata polja se odbijaju sa 422; popust kod rezervacije računa server, nije ulazno polje |
| 3 | **Curenje ličnih podataka u logove** (ime gosta) i **log injection** (`\n` u imenu pravi lažne zapise) | Loguju se samo tip sobe i broj noći; ime gosta ne smije sadržati kontrolne znakove. Pokriveno testom `test_log_ne_sadrzi_ime_gosta` |
| 4 | **Reflektovanje unosa u porukama o grešci** (podrazumijevani FastAPI odgovor vraća polje `input`, što može vratiti lične podatke ili skriptu) | Sopstveni handler za `RequestValidationError` vraća samo `polje` i `poruka`. Test `test_odgovor_na_gresku_ne_vraca_korisnicki_unos` |
| 5 | **Ranjive zavisnosti** | Verzije su fiksirane u `requirements*.txt`; `pip-audit` se pokreće lokalno i u CI-ju |
| 6 | **Tajne u kodu** | API ne koristi ključeve ni lozinke; ako zatrebaju, čitaju se iz varijabli okruženja. `.env` je u `.gitignore`. Ruff pravila `S105`–`S107` i bandit prijavljuju lozinke upisane u kod |

Ostale provjere: nema SQL-a ni poziva shell-a (nema prostora za SQL/command injection), nema
`pickle`/`yaml.load`/`eval` (nema nesigurne deserijalizacije), JSON se parsira standardnim
parserom.

## Rezultati bezbjednosnih provjera

**bandit -r src/**

```
Test results:
        No issues identified.
Code scanned:
        Total lines of code: 130
        Total lines skipped (#nosec): 0
```

**pip-audit -r requirements-dev.txt** (fastapi 0.165.0, pydantic 2.14.4, uvicorn 0.54.0 i alati)

```
No known vulnerabilities found
```

Nijedan nalaz nije isključen (`# nosec` / `noqa`). Jedino ruff izuzeće je `S101` (upotreba
`assert`) u `tests/`, jer je `assert` standardni način provjere u pytest-u, a testovi se ne
izvršavaju u produkciji.

### Preostali (prihvaćeni) rizici

- **Nema autentifikacije ni ograničenja broja zahtjeva.** API samo računa cijene iz javnog
  cjenovnika, ne čuva podatke i ne mijenja stanje, pa nema podataka koje treba štititi. Prije
  javnog izlaganja treba ga staviti iza reverse proxy-ja (rate limiting, ograničenje veličine
  tijela zahtjeva, HTTPS).
- **`/docs` je javno dostupan.** Za ovaj servis to je namjerno (dokumentacija API-ja); ne otkriva
  ništa što nije već vidljivo iz samih endpointa.
- **Upozorenje pri testovima** `StarletteDeprecationWarning: Using httpx with starlette.testclient
  is deprecated` dolazi iz same biblioteke Starlette, ne iz našeg koda. Testovi rade ispravno;
  prelazak na novi HTTP klijent treba uraditi kada FastAPI dokumentuje preporučenu zamjenu.
