# Analiza scenarija: izbor šablona (zadatak sa časa, 2. dio)

```bash
python main.py        # demonstracija scenarija A i C
pytest -v             # testovi
```

## 1. Imenovanje šablona

| Scenarij | Šablon | Zašto |
|---|---|---|
| **A** – obavještenje na e-poštu, Slack i SMS kad tačnost padne ispod praga | **Observer** | Jedan događaj, više nezavisnih primalaca. Monitor ne zna ko sluša; novi kanal = nova pretplata, bez izmjene monitora. |
| **B** – autentikacija → ograničenje broja zahtjeva → validacija → model | **Chain of Responsibility** | Niz provjera kroz koje zahtjev prolazi redom; svaka može da ga zaustavi. Karike se dodaju/preslažu bez diranja ostalih. |
| **C** – četiri načina obračuna cijene (standardna, studentska, akcijska, VIP) birana u toku rada | **Strategy** | Isti zadatak (obračun), različiti algoritmi, zamjenjivi u runtime-u. |
| **D** – isti koraci za svaki model (učitavanje, priprema, treniranje, evaluacija), razlikuje se samo treniranje | **Template Method** | Fiksan redoslijed koraka u baznoj klasi, podklase mijenjaju samo korak `treniraj()`. |

## 2. Dijagram klasa

```mermaid
classDiagram
    %% A - Observer
    class MonitorTacnosti {
        -prag: float
        -pretplatnici: list~Pretplatnik~
        +pretplati(pretplatnik)
        +prijavi_tacnost(model, tacnost)
    }
    class Pretplatnik {
        <<Callable[[str], None]>>
    }
    MonitorTacnosti o--> "*" Pretplatnik
    Pretplatnik <|.. email
    Pretplatnik <|.. slack
    Pretplatnik <|.. sms

    %% B - Chain of Responsibility (skica)
    class Karika {
        <<abstract>>
        -sljedeca: Karika
        +obradi(zahtjev)
    }
    Karika <|-- Autentikacija
    Karika <|-- OgranicenjeZahtjeva
    Karika <|-- Validacija
    Karika --> Karika : sljedeca

    %% C - Strategy
    class Obracun {
        <<Callable[[float], float]>>
    }
    Obracun <|.. standardna
    Obracun <|.. studentska
    Obracun <|.. akcijska
    Obracun <|.. vip
    class izaberi_obracun {
        <<funkcija>>
        +izaberi_obracun(naziv) Obracun
    }
    izaberi_obracun ..> Obracun

    %% D - Template Method (skica)
    class TreningModela {
        <<abstract>>
        +pokreni()
        #ucitaj()
        #pripremi()
        #treniraj()*
        #evaluiraj()
    }
    TreningModela <|-- LinearnaRegresija
    TreningModela <|-- NeuronskaMreza
```

## 3. Implementacija (scenariji A i C)

- `obavjestenja.py` – **A / Observer**: `MonitorTacnosti` + kanali `email`, `slack`, `sms`.
  Pretplatnici su obične funkcije `(poruka) -> None`, ne klase.
- `cijene.py` – **C / Strategy**: četiri funkcije obračuna u rječniku `OBRACUNI`,
  `izaberi_obracun(naziv)` bira jednu u toku rada, nepoznat naziv → `NepoznatObracun`.
- `test_sabloni.py` – 7 testova (obavještavanje ispod/iznad praga, sva 4 obračuna, nepoznat obračun).

## 4. Kritika – šta je u rješenju suvišno

Zatraženo od AI asistenta: *„šta je u ovom rješenju suvišno?“* Odgovor:

- **Strategy kao klase bi bio suvišan.** Prva ideja je obično `class StudentskiObracun(Obracun)`
  × 4 – četiri klase sa po jednom metodom koja množi broj. U Pythonu je funkcija već
  „objekat sa jednom metodom“, pa su strategije ovdje funkcije u rječniku. Kad bi obračuni
  bili samo različiti procenti, ni funkcije ne bi trebale – dovoljan bi bio
  `{"studentska": 0.8, ...}`. Funkcije su ostavljene jer realno VIP/akcijski obračun
  često ima i drugačiju logiku (minimalni iznos, ograničen period).
- **Observer: klasa `MonitorTacnosti` je na granici.** Ima stanje (prag + lista pretplatnika),
  pa klasa ima smisla, ali interfejs `Pretplatnik` kao posebna klasa bi bio suvišan –
  dovoljan je tip `Callable[[str], None]`. Nema metode `odjavi()` jer je zadatak ne traži.
- **Sopstveni izuzetak `NepoznatObracun`** je granični slučaj – `KeyError` bi radio, ali
  poruka sa listom dozvoljenih naziva je korisnija od `KeyError: 'zlatni'`.
- **B i D nisu implementirani.** Za B, u praksi bi se prvo koristio middleware postojećeg
  framework-a (npr. FastAPI/Flask) umjesto ručno pravljenog lanca. Za D, Template Method
  je opravdan tek ako postoji više modela; za jedan model je dovoljna obična funkcija.

## 5. Predstavljanje (≈ 2 minuta)

1. **Pregled (20 s):** A = Observer, B = Chain of Responsibility, C = Strategy, D = Template Method.
2. **A – Observer (30 s):** monitor ne zna za e-poštu, Slack i SMS; samo poziva sve pretplatnike
   kad tačnost padne ispod praga. Novi kanal (npr. Teams) = jedna funkcija + `pretplati()`.
3. **C – Strategy (30 s):** četiri obračuna su četiri funkcije u rječniku; bira se po nazivu u
   toku rada, a nepoznat naziv daje jasnu grešku.
4. **Kritika (30 s):** šabloni su korišćeni u „laganoj“ Python formi – funkcije umjesto klasa
   gdje god strategija/pretplatnik ima samo jednu metodu. Klasa ostaje samo tamo gdje postoji
   stanje (monitor).
5. **Zaključak (10 s):** šablon je ideja, ne obavezan broj klasa.

## Rad sa AI alatom

Kod je generisan uz pomoć Claude Code (model Claude Opus 5.5), na osnovu slike slajda sa zadatkom.
Napomena: tekst na slajdu je bio mutan, scenariji su pročitani koliko je bilo moguće – provjeriti sa originalnim slajdom.
