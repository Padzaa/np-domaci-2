# Mini projekat 2: mini okvir za ML eksperimente

Mali Python okvir za pokretanje i poređenje klasifikacionih modela (scikit-learn), napravljen
oko pet projektnih šablona. Demonstracija je na skupu **iris**.

| Šablon | Gdje | Uloga |
|--------|------|-------|
| **Factory** | `modeli.py` – `ModelFactory` | pravi model po imenu (`linearni`, `stablo`, `knn`); novi model se dodaje dekoratorom `@ModelFactory.registruj("ime")`, bez izmjene factory klase |
| **Strategy** | `metrike.py` – `Metrika` i `Tacnost`, `Preciznost`, `Odziv`, `F1` | metrike su zamjenjive strategije sa istom metodom `izracunaj` |
| **Observer** | `posmatraci.py` – `Subjekt`, `KonzolniLogger`, `IstorijaPosmatrac` | eksperiment šalje događaje (`pocetak`, `trening_zavrsen`, `metrika`, `vrijeme`, `kraj`) svim prijavljenim posmatračima |
| **Template Method** | `eksperiment.py` – `Eksperiment.pokreni` | fiksan tok: učitaj → podijeli → pripremi → napravi model → treniraj → evaluiraj; podklase mijenjaju samo korake (`IrisEksperiment` učitava iris i standardizuje obilježja) |
| **Decorator** | `dekoratori.py` – `@mjeri_vrijeme` | mjeri trajanje `treniraj` i `evaluiraj`; kod eksperimenta trajanje šalje posmatračima kao događaj `vrijeme`, kod obične funkcije ga loguje |

## Dijagram klasa

```mermaid
classDiagram
    direction LR

    class ModelFactory {
        -_registar: dict~str, Konstruktor~
        +registruj(ime)$ dekorator
        +napravi(ime, **parametri)$ Klasifikator
        +dostupni()$ list~str~
        +odjavi(ime)$
    }
    class Klasifikator {
        <<Protocol>>
        +fit(X, y)
        +predict(X)
    }
    ModelFactory ..> Klasifikator : pravi
    Klasifikator <|.. LogisticRegression : linearni
    Klasifikator <|.. DecisionTreeClassifier : stablo
    Klasifikator <|.. KNeighborsClassifier : knn

    class Metrika {
        <<abstract>>
        +ime: str
        +izracunaj(y_stvarno, y_predvidjeno)* float
    }
    Metrika <|-- Tacnost
    Metrika <|-- Preciznost
    Metrika <|-- Odziv
    Metrika <|-- F1

    class Posmatrac {
        <<Protocol>>
        +azuriraj(dogadjaj, podaci)
    }
    class Subjekt {
        -_posmatraci: list~Posmatrac~
        +dodaj(posmatrac)
        +ukloni(posmatrac)
        +obavijesti(dogadjaj, **podaci)
    }
    class IstorijaPosmatrac {
        +dogadjaji: list
        +imena() list~str~
    }
    Posmatrac <|.. KonzolniLogger
    Posmatrac <|.. IstorijaPosmatrac
    Subjekt o-- "0..*" Posmatrac

    class Eksperiment {
        <<abstract>>
        +ime_modela: str
        +metrike: list~Metrika~
        +test_udio: float
        +seed: int
        +pokreni() Rezultat
        +ucitaj_podatke()* tuple
        +podijeli(X, y) tuple
        +pripremi(X_trening, X_test) tuple
        +treniraj(model, X, y) «@mjeri_vrijeme»
        +evaluiraj(model, X, y) dict «@mjeri_vrijeme»
    }
    class IrisEksperiment {
        +ucitaj_podatke() tuple
        +pripremi(X_trening, X_test) tuple
    }
    class Rezultat {
        <<dataclass>>
        +model: str
        +metrike: dict~str, float~
    }
    class mjeri_vrijeme {
        <<decorator>>
    }

    Subjekt <|-- Eksperiment
    Eksperiment <|-- IrisEksperiment
    Eksperiment o-- "1..*" Metrika
    Eksperiment ..> ModelFactory : koristi
    Eksperiment ..> Rezultat : vraća
    mjeri_vrijeme ..> Subjekt : obavijesti("vrijeme")
```

## Struktura

```
mini_projekat_2/
  src/ml_okvir/
    modeli.py       Factory: registar i pravljenje modela
    metrike.py      Strategy: metrike (makro prosjek za više klasa)
    posmatraci.py   Observer: Subjekt, KonzolniLogger, IstorijaPosmatrac
    dekoratori.py   Decorator: @mjeri_vrijeme
    eksperiment.py  Template Method: Eksperiment, IrisEksperiment, Rezultat
    __main__.py     demonstracija na skupu iris
  tests/            28 pytest testova
  pyproject.toml    konfiguracija ruff, mypy i pytest
  requirements.txt / requirements-dev.txt
```

## Instalacija i pokretanje

```bash
cd mini_projekat_2
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt

PYTHONPATH=src python -m ml_okvir     # demonstracija
pytest                                # testovi
ruff check . && mypy src/             # stil i tipovi (strict)
```

## Upotreba

```python
from ml_okvir import IrisEksperiment, KonzolniLogger, Tacnost, F1

eksperiment = IrisEksperiment("knn", [Tacnost(), F1()], test_udio=0.3, seed=42, n_neighbors=5)
eksperiment.dodaj(KonzolniLogger())
rezultat = eksperiment.pokreni()
print(rezultat.metrike)   # {'tacnost': 0.9111..., 'f1': 0.9095...}
```

Novi model i novi skup podataka:

```python
from sklearn.svm import SVC
from sklearn.datasets import load_wine
from ml_okvir import Eksperiment, ModelFactory

ModelFactory.registruj("svm")(SVC)

class WineEksperiment(Eksperiment):
    def ucitaj_podatke(self):
        return load_wine(return_X_y=True)
```

## Demonstracija na skupu iris

Izlaz `python -m ml_okvir` (70 % trening / 30 % test, stratifikovano, `seed=42`; vremena zavise
od računara):

```
[pocetak] model=knn
[trening_zavrsen] model=knn, broj_primjera=105
[vrijeme] korak=treniraj, sekunde=0.0007
[metrika] ime=tacnost, vrijednost=0.9111
...
       model |      tacnost |   preciznost |        odziv |           f1 | trening [ms]
         knn |       0.9111 |       0.9298 |       0.9111 |       0.9095 |         0.65
    linearni |       0.9111 |       0.9155 |       0.9111 |       0.9107 |         4.22
      stablo |       0.9111 |       0.9155 |       0.9111 |       0.9107 |         1.11
```

Sva tri modela imaju tačnost oko 91 % na test skupu od 45 primjera (41 tačan). Iris je mali i
lako razdvojiv skup, pa razlike između modela ovdje nisu značajne.

## Testovi

`pytest` – 28 testova u 4 fajla:

- `test_modeli.py` – factory pravi pravu klasu za svako ime, svaki put novu instancu, prosljeđuje
  parametre, daje jasnu grešku za nepoznat model i podržava registraciju novog modela.
- `test_metrike.py` – tačne vrijednosti metrika na malom primjeru izračunatom ručno, 1.0 za
  savršenu predikciju, jedinstvena imena.
- `test_posmatraci_i_dekorator.py` – svi posmatrači dobijaju događaj, uklonjeni ne dobija,
  dekorator šalje trajanje posmatračima i čuva ime/docstring funkcije.
- `test_eksperiment.py` – svi modeli na iris-u imaju tačnost > 85 %, koraci Template Method-a
  idu tačnim redom, podjela je stratifikovana, isti seed daje iste rezultate, neispravna
  konfiguracija se odbija.

## Upotreba AI alata

Projekat je urađen uz pomoć **Claude Code** (model Claude Opus 5.5) u terminalu.

**Kako je korišćen:**

1. Kao ulaz AI je dobio sliku sa tekstom zadatka. Iz postojećeg `mini_projekat_3` preuzeo je
   strukturu (`src/` raspored, `pyproject.toml` sa ruff/mypy/pytest, CI), da projekti u
   repozitorijumu budu ujednačeni.
2. AI je napisao kod okvira, testove, ovaj README i Mermaid dijagram.
3. Sve je provjereno pokretanjem: `pytest` (28 testova prolazi), `ruff check`, `ruff format`,
   `mypy --strict` i demonstracija `python -m ml_okvir`.

**Šta su provjere otkrile i šta je ispravljeno:**

- **Greška u Observer-u koju je otkrio test.** `Subjekt.dodaj` je prvo provjeravao duplikate
  preko `posmatrac not in lista`, što koristi `==`. `IstorijaPosmatrac` je dataclass, pa su dvije
  različite prazne istorije bile "jednake" i druga se nije prijavljivala. Test
  `test_svi_posmatraci_dobijaju_dogadjaj` je pao; ispravka je poređenje po identitetu (`is`).
- Ruff je predložio modernu sintaksu za generičke funkcije (`def mjeri_vrijeme[**P, R]`), a mypy
  je prijavio nepotreban `type: ignore`; oboje je ispravljeno.

**Odluke donesene u toku rada:**

- Standardizacija (`StandardScaler`) se uči samo na trening skupu, u koraku `pripremi`, da
  informacije iz test skupa ne bi "procurile" u model.
- Dekorator `@mjeri_vrijeme` ne zna za eksperiment: ako je metoda pozvana nad `Subjekt`-om,
  šalje događaj `vrijeme`, inače samo loguje. Tako se može koristiti i na običnim funkcijama.
- `pokreni` je označen sa `@final`, jer je smisao Template Method-a da podklase ne mijenjaju tok
  eksperimenta, nego samo njegove korake.

**Ograničenja AI pomoći:** AI je napisao početne verzije koda, ali nije mogao da garantuje
ispravnost bez pokretanja. Greška u Observer-u se ne bi primijetila samo čitanjem koda, otkrio
ju je test. Zato je svaka tvrdnja u ovom README-u (broj testova, rezultati, vremena) provjerena
pokretanjem.
