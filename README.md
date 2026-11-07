# Mini projekat 1: refaktoring obrade rezervacija

Napredno programiranje (FIST4NP) — refaktoring monolitnog skripta za obradu hotelskih
rezervacija u klase i funkcije, uz primjenu principa **S** (Single Responsibility) i
**D** (Dependency Inversion).

## Pokretanje

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python main.py      # obrada data/rezervacije.csv, izvještaj na konzolu
pytest -v           # testovi
```

## Struktura

```
legacy/obrada_rezervacija_monolit.py   polazni monolitni skript (za poređenje)
rezervacije/
  modeli.py         dataclass modeli: SirovaRezervacija, Rezervacija, RezultatObrade...
  protokoli.py      Protocol: IzvorRezervacija, Izvjestavac
  validacija.py     sirovi zapis -> validirana Rezervacija
  cjenovnik.py      pravila cijene (cijena po noći, popust za 7+ noći)
  servis.py         ObradaRezervacija — orkestracija, zavisi samo od protokola
  izvori.py         CsvIzvorRezervacija (implementira IzvorRezervacija)
  izvjestavanje.py  KonzolniIzvjestavac, FajlIzvjestavac (implementiraju Izvjestavac)
main.py             composition root — jedino mjesto gdje se biraju konkretne klase
tests/              pytest testovi sa zamjenskim izvorom podataka
```

## Primijenjeni principi

**S — Single Responsibility.** U monolitu je jedna funkcija `obradi()` čitala CSV,
validirala, računala cijene, štampala i upisivala fajl. Sada svaka odgovornost ima
svoj modul i svoj razlog za promjenu:

| Promjena zahtjeva        | Mijenja se samo      |
|--------------------------|----------------------|
| novi format datuma       | `validacija.py`      |
| nove cijene / popust     | `cjenovnik.py`       |
| podaci iz baze umjesto CSV | nova klasa u `izvori.py` |
| izvještaj u drugom formatu | nova klasa u `izvjestavanje.py` |

**D — Dependency Inversion.** `ObradaRezervacija` ne zna za CSV ni za `print`. Prima
bilo šta što zadovoljava `IzvorRezervacija` i `Izvjestavac` (strukturalno tipiziranje
preko `typing.Protocol`, bez nasljeđivanja). Konkretne implementacije se biraju u
`main.py` i ubrizgavaju kroz konstruktor.

**Protocol za izvor podataka i izvještavanje** — `rezervacije/protokoli.py`.

**Tipovi** — svi moduli imaju type hintove; sirovi string podaci (`SirovaRezervacija`)
su odvojeni od validiranih (`Rezervacija` sa `date`, `int`, `TipSobe` enum).

## Testovi

`tests/conftest.py` definiše zamjenske implementacije protokola:

- `MemorijskiIzvor` — vraća rezervacije iz liste, bez fajla
- `SnimajuciIzvjestavac` — pamti primljeni rezultat da bi test mogao da ga provjeri

`tests/test_obrada.py` (7 testova):

1. cijena se računa kao broj noći × cijena sobe
2. popust od 10 % za 7 i više noći
3. neispravne rezervacije (4 slučaja: obrnut datum, nepostojeći datum, nepoznat tip sobe, 0 gostiju) završavaju u greškama
4. izvještavač dobija kompletan rezultat sa tačnim ukupnim prihodom

## Rad sa AI alatom

Kod je generisan uz pomoć Claude Code (model Claude Opus 5.5).

### Upotrijebljeni upiti

1. *„implementirati ovo“* + slika slajda sa zadatkom Mini projekta 1 (zadatak 1–5).
2. *„postaraj se da prati principe koji su potrebni, i ne over engineeruj kodove“*

### Ispravke generisanog koda

1. **Prekomplikovana prva verzija.** Prvi generisani kod je imao više nego što zadatak
   traži: `SlozeniIzvjestavac` (composite za više izvještavača odjednom), konfigurabilnu
   klasu `Cjenovnik` koja se ubrizgava u servis, `argparse` u `main.py`, provjeru
   obaveznih CSV kolona i pomoćnu funkciju `u_gresku`. Nakon drugog upita sve to je
   uklonjeno — cjenovnik je sveden na konstante i jednu funkciju, servis prima samo
   izvor i izvještavač, a broj testova smanjen sa 11 na 7 (ostali su oni koji
   testiraju stvarna poslovna pravila).
2. **Netipiziran parametar.** `SlozeniIzvjestavac.__init__` je u prvoj verziji primao
   `izvjestavaci: Iterable` bez tipa elementa — ispravljeno u `Iterable[Izvjestavac]`
   (klasa je kasnije uklonjena u okviru ispravke 1).
3. **Pokušaj brisanja `main.py`.** AI je htio obrisati prazan `main.py` koji je
   napravio PyCharm; umjesto toga taj fajl je iskorišćen kao composition root.
4. **Provjera ponašanja.** Rezultat refaktorisane verzije upoređen je sa monolitom nad
   istim CSV-om: obje daju 3 validne rezervacije, prihod 1096.00 EUR i 4 greške.

<!-- Dopuniti eventualnim sopstvenim izmjenama nakon pregleda koda. -->
