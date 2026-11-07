# Izbor i obrazloženje šablona (zadatak sa časa)

```bash
python main.py        # učitava tarifu iz config/tarifa.json i štampa cijene
pytest -v             # testovi
```

## 1. Imenovanje šablona i obrazloženje

| Scenarij | Šablon | Obrazloženje |
|---|---|---|
| **A** – tarifa po nazivu iz konfiguracije | **Factory** (Simple Factory / Factory Method) | Koju klasu instancirati zna se tek u toku izvršavanja (string iz fajla). Fabrika je jedino mjesto koje mapira naziv → klasu; ostatak koda radi samo sa `Tarifa`. Nepoznat naziv se odbija na jednom mjestu. |
| **B** – stari sistem vraća cijenu u centima, ostatak očekuje eure | **Adapter** | Postojeći interfejs ne odgovara očekivanom, a stari sistem ne smijemo/ne želimo mijenjati. Adapter omotava stari sistem i pretvara `cijena_u_centima()` u `cijena()` u eurima. |
| **C** – rezervacija = dostupnost + obračun + naplata + potvrda, poziva se sa 5 mjesta | **Facade** | Klijenti ne treba da znaju redoslijed četiri podsistema. Jedna metoda `rezervisi(...)` sakriva složenost i uklanja dupliranje na 5 mjesta. |
| **D** – popust i boravišna taksa u različitim kombinacijama | **Decorator** | Dodaci se slažu jedan na drugi u proizvoljnom redoslijedu bez eksplozije podklasa (`TarifaSaPopustomITaksom`, `TarifaSaTaksom`...). Svaki dodatak ima isti interfejs kao tarifa. |

## 2. Dijagram klasa

```mermaid
classDiagram
    class Tarifa {
        <<Protocol>>
        +cijena(broj_noci) float
    }
    class StandardnaTarifa
    class SezonskaTarifa
    class PromotivnaTarifa
    Tarifa <|.. StandardnaTarifa
    Tarifa <|.. SezonskaTarifa
    Tarifa <|.. PromotivnaTarifa

    %% Scenarij A - Factory
    class fabrika {
        <<module tarife.py>>
        +napravi_tarifu(naziv) Tarifa
        +ucitaj_tarifu(putanja) Tarifa
    }
    fabrika ..> Tarifa : kreira
    fabrika ..> NepoznataTarifa : baca
    class NepoznataTarifa
    ValueError <|-- NepoznataTarifa

    %% Scenarij D - Decorator
    class Popust {
        -tarifa: Tarifa
        -procenat: float
        +cijena(broj_noci) float
    }
    class BoravisnaTaksa {
        -tarifa: Tarifa
        -iznos_po_noci: float
        +cijena(broj_noci) float
    }
    Tarifa <|.. Popust
    Tarifa <|.. BoravisnaTaksa
    Popust o--> Tarifa : omotava
    BoravisnaTaksa o--> Tarifa : omotava

    %% Scenarij B - Adapter (samo skica)
    class StariSistemCijena {
        +cijena_u_centima(broj_noci) int
    }
    class AdapterStarogSistema {
        -stari: StariSistemCijena
        +cijena(broj_noci) float
    }
    Tarifa <|.. AdapterStarogSistema
    AdapterStarogSistema --> StariSistemCijena

    %% Scenarij C - Facade (samo skica)
    class RezervacijaFasada {
        +rezervisi(gost, soba, od, do) Potvrda
    }
    RezervacijaFasada --> Dostupnost
    RezervacijaFasada --> Obracun
    RezervacijaFasada --> Naplata
    RezervacijaFasada --> SlanjePotvrde
```

## 3. Implementacija (scenariji A i D)

- `tarife.py` – **A / Factory**: protokol `Tarifa`, tri tarife, `napravi_tarifu()` i `ucitaj_tarifu()`.
- `dodaci.py` – **D / Decorator**: `Popust` i `BoravisnaTaksa`, oba primaju i vraćaju `Tarifa`.
- `config/tarifa.json` – naziv aktivne tarife.
- `main.py` – primjer upotrebe (kombinacije dekoratora).

A i D su izabrani jer se prirodno nadovezuju: fabrika daje tarifu, dekoratori je dopunjuju.

## 4. Testiranje

`test_tarife.py` (7 testova):

- fabrika vraća odgovarajuću klasu za sva tri naziva
- **nepoznat naziv izaziva `NepoznataTarifa`** sa porukom koja navodi pogrešan naziv i dozvoljene vrijednosti:
  `Nepoznata tarifa 'zimska'. Dozvoljene tarife: promotivna, sezonska, standardna`
- isto i kad pogrešan naziv dođe iz konfiguracionog fajla
- redoslijed dekoratora daje različit rezultat (popust pa taksa = 94.00, taksa pa popust = 93.60) –
  dokaz da je kombinovanje stvarno fleksibilno, ali i da redoslijed treba svjesno izabrati.

## 5. Procjena – da li je šablon zaista potreban?

| Scenarij | Potreban? | Procjena |
|---|---|---|
| **A** Factory | **Da, u laganoj formi.** | Izbor po stringu mora negdje postojati; rječnik `naziv → klasa` + jedna funkcija je dovoljan. Puna hijerarhija fabrika (Abstract Factory, klasa po fabrici) bi bila over-engineering za tri tarife. |
| **B** Adapter | **Da.** | Stari sistem se ne mijenja, a bez adaptera bi se `/ 100` rasulo po kodu i lako zaboravilo (greška ×100). Adapter je mala klasa sa jasnom koristi. |
| **C** Facade | **Da.** | Pet mjesta koja ponavljaju isti niz od četiri koraka je pravo dupliranje; svaka promjena redoslijeda (npr. naplata prije potvrde) bi se morala raditi 5 puta. |
| **D** Decorator | **Uslovno.** | Opravdan je jer se traže *različite kombinacije* i redoslijed je bitan. Da postoji samo jedna fiksna kombinacija (uvijek popust pa taksa), dovoljna bi bila obična funkcija `konacna_cijena(tarifa, popust, taksa)`. |

## Rad sa AI alatom

Kod je generisan uz pomoć Claude Code (model Claude Opus 5.5), na osnovu slike slajda sa zadatkom.
Upit: *„napravi folder u naprednoP zadatak sa casa i odradi ovaj“*.

<!-- Dopuniti sopstvenim izmjenama nakon pregleda koda. -->
