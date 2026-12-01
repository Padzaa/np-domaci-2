# Mini projekat 4: optimizacija i skaliranje

Napredno programiranje (FIST4NP), nedjelja 8. Ubrzanje i skaliranje obrade hotelskih
rezervacija iz Mini projekta 1 (isti format CSV-a `id,gost,tip_sobe,datum_od,datum_do,broj_gostiju`
i isti cjenovnik: single 40 €, double 65 €, suite 120 €, 10 % popusta za 7 i više noći).

## Pokretanje

```bash
cd mini_projekat_4
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

pytest                                                  # sve varijante daju isti rezultat
PYTHONPATH=src python skripte/profilisanje.py           # korak 2: timeit + cProfile
PYTHONPATH=src py-spy record -o rezultati/pyspy_sporo.svg -- python skripte/profilisanje.py
PYTHONPATH=src python skripte/mjerenje_ubrzanja.py      # korak 3: tabela + grafik ubrzanja
PYTHONPATH=src python skripte/mjerenje_dask.py          # korak 4: 20 mil. redova (~1 GB CSV)
```

`mjerenje_dask.py` prvi put generiše `podaci_veliki/` (40 CSV fajlova po 500 000 redova).
Folder nije u gitu.

## Struktura

```
src/obrada/
  zajednicko.py   cjenovnik u centima, kalendar, dataclass Rezultat (+ sabiranje, poređenje)
  podaci.py       generisanje sintetičkih rezervacija (~4 % namjerno neispravnih)
  sporo.py        1. polazna funkcija, red po red (stil monolita iz mini projekta 1)
  brzo.py         3. NumPy (vektorizovano) i Numba (@njit) verzija
  skaliranje.py   4. Dask map-reduce preko više CSV fajlova
skripte/          profilisanje, mjerenje ubrzanja, mjerenje Dask skaliranja
tests/            dokaz da sve varijante daju identičan rezultat
rezultati/        izlazi mjerenja: profil, CSV tabele, grafici, py-spy flame graph
```

## 1. Spora funkcija

`obradi_sporo(df)` za svaku rezervaciju:

1. parsira `datum_od` / `datum_do` (`datetime.strptime`),
2. odbacuje neispravne (datum_do ≤ datum_od, 0 gostiju, nepoznat tip sobe),
3. računa cijenu (u centima, sa popustom za 7+ noći) i sabira prihod po tipu sobe,
4. računa **dnevnu popunjenost**, tj. broj zauzetih soba za svaku noć 2024–2026, tako što
   prolazi kroz svaku noć boravka i povećava brojač u rječniku.

Rezultat (`Rezultat`) sadrži prihod po tipu sobe, niz popunjenosti (1 096 dana), broj validnih i
broj odbijenih rezervacija. Iznosi se čuvaju kao cijeli brojevi u centima, pa se rezultati svih
varijanti mogu porediti na **potpunu jednakost** (`np.array_equal`), bez tolerancije.

## 2. Profilisanje: usko grlo

`skripte/profilisanje.py`, 200 000 rezervacija ([`rezultati/profil_sporo.txt`](rezultati/profil_sporo.txt)):

```
timeit obradi_sporo (200k redova, najbolje od 3): 2.754 s

   ncalls  tottime  cumtime  filename:lineno(function)
   400000    2.087    3.890  _strptime.py:293(_strptime)
        1    1.825    6.644  sporo.py:20(obradi_sporo)
  3310140    0.545    0.545  {method 'get' of 'dict' objects}
   400000    0.301    4.190  _strptime.py:551(_strptime_datetime)
```

(cProfile sam usporava kod, zato je ukupno 6.6 s, a timeit 2.75 s.)

Dva uska grla:

- **`datetime.strptime` ≈ 60 % vremena.** 400 000 poziva (2 po redu), a svaki prolazi kroz
  regex i provjeru `locale`.
- **Petlja po noćima ≈ 30–35 %** (`tottime` same funkcije + `dict.get`): za svaku validnu
  rezervaciju rječnik se ažurira jednom po noći, u prosjeku 11 puta (~2,1 mil. ažuriranja na
  200k redova). Ostatak od 3,3 mil. `dict.get` poziva dolazi iz samog `strptime`, koji interno
  pretražuje svoje keševe.

Zašto je `strptime` toliko skup? Implementiran je u **čistom Pythonu** (`_strptime.py`), a ne u
C-u. Svaki poziv:

1. uzima lock i provjerava trenutni `locale` (`getlocale` → `normalize` → `_parse_localename` →
   `setlocale`; sve se vidi u profilu, iako format `%Y-%m-%d` ne zavisi od jezika),
2. iz keša uzima regex za format i radi `re.match` + `groupdict()`,
3. svako polje pretvara sa `int()` i računa pomoćna polja (dan u sedmici, dan u godini),
4. tek onda pravi `datetime` objekat, a mi od njega uzimamo `.date()`.

Izmjereno na 200 000 istih stringova `"2026-07-01"` (najbolje od 3):

| Metod | ns po datumu | Implementacija |
|---|---:|---|
| `datetime.strptime(s, "%Y-%m-%d")` | 3 166 | čist Python |
| `date.fromisoformat(s)` | 79 | C, samo ISO format |
| `pd.to_datetime(kolona, format=...)` | 131 | C/Cython, vektorizovano |

Za ISO datume već bi zamjena `strptime` → `date.fromisoformat` ubrzala parsiranje ~40×, i bez
NumPy-ja.

Isto potvrđuje i py-spy flame graph [`rezultati/pyspy_sporo.svg`](rezultati/pyspy_sporo.svg)
(otvoriti u browseru).

## 3. Ubrzanje (NumPy, Numba): isti rezultat

`brzo.py` napada oba uska grla:

| Usko grlo | NumPy verzija | Numba verzija |
|---|---|---|
| `strptime` po redu | `pd.to_datetime(format=...)` za cijelu kolonu odjednom (C kod), pa datumi postaju cijeli brojevi (dan od 1.1.2024.) | isto (zajednička `pripremi_kolone`) |
| validacija + cijena | boolean maske i `np.where` nad cijelim nizom | `@njit` petlja kompajlirana u mašinski kod |
| petlja po noćima | **niz razlika**: +1 na dan dolaska, −1 na dan odlaska, `np.cumsum`. O(n + dana) umjesto O(n · noći) | ista petlja po noćima, ali nad `int64` nizom umjesto `dict` |

Isti rezultat provjeravaju `tests/test_isti_rezultat.py` (pytest) i `mjerenje_ubrzanja.py`, koja
prije svakog mjerenja radi `assert f(df).isti_kao(obradi_sporo(df))`.

### Testovi i granični slučajevi

`isti_kao` poredi prihod, cijeli niz popunjenosti (1 096 dana), broj validnih i odbijenih na
potpunu jednakost. 22 testa pokrivaju:

- poređenje NumPy/Numba sa sporom verzijom na 50 000 redova i na još 3 slučajna skupa,
- ručno izračunat mali primjer (cijene, popust, odbijanja),
- **prag popusta**: 6 noći bez popusta, 7 noći sa popustom,
- **isti dan dolaska i odlaska** (0 noći) se odbija. Generator pravi samo 1–21 ili negativan broj
  noći, pa ovaj slučaj ranije nije bio pokriven (`<=` naspram `<` ne bi bio otkriven),
- **prazan ulaz**,
- **boravak preko granice kalendara** (dolazak 30.12.2023, odlazak 3.1.2027),
- Dask rezultat = spora verzija nad istim fajlovima.

**Ovi testovi su našli bug u sve tri verzije.** Za boravak koji prelazi granicu kalendara spora
verzija je pucala (`IndexError`), a noći prije 2024. bi negativnim indeksom tiho upisala na kraj
niza. NumPy je pucao (`bincount` sa negativnim brojem), a **Numba je tiho vraćala pogrešan
rezultat**, jer `@njit` ne provjerava granice niza i pisala je van memorije niza. Ispravka u sve
tri verzije: prihod se računa za cijeli boravak, a popunjenost samo za noći unutar kalendara.
Slučajni generator nikad nije pravio takve boravke, pa ih „isti rezultat na slučajnim podacima“
nije mogao otkriti.

Svjesno nepokriveno: neispravan format datuma (npr. `"2026-13-45"`). Sve tri verzije tada
podižu izuzetak, ali taj slučaj nije testiran.

### Tabela ubrzanja ([`rezultati/ubrzanje.csv`](rezultati/ubrzanje.csv))

Vrijeme je najbolje od 3 ponavljanja (`timeit.repeat`). Za spora mjerenja na 500k i 1M rađeno je
1 ponavljanje. Numba je kompajlirana prije mjerenja.

| Rezervacija | Sporo (Python) | NumPy | Numba | Ubrzanje NumPy | Ubrzanje Numba |
|---:|---:|---:|---:|---:|---:|
| 10 000 | 0.123 s | 0.0038 s | 0.0037 s | **32.6×** | **33.5×** |
| 100 000 | 1.309 s | 0.0345 s | 0.0343 s | **37.9×** | **38.1×** |
| 500 000 | 6.257 s | 0.1834 s | 0.1778 s | **34.1×** | **35.2×** |
| 1 000 000 | 13.405 s | 0.3869 s | 0.3860 s | **34.6×** | **34.7×** |

![Grafik ubrzanja](rezultati/ubrzanje.png)

Cilj od 5× je premašen otprilike 7 puta.

**Zašto su NumPy i Numba jednako brzi?** Obje koriste istu `pripremi_kolone`, a ona je skoro
cijelo vrijeme izvršavanja. Raspodjela na 1 mil. redova (najbolje od 5):

| Dio | Vrijeme | Udio |
|---|---:|---:|
| `pd.to_datetime` × 2 (parsiranje datuma) | 0,288 s | 69 % |
| `get_indexer` (tip sobe → kod) | 0,075 s | 18 % |
| NumPy računica (maske, cijene, niz razlika) | 0,047 s | 11 % |
| *(za poređenje)* Numba jezgro | 0,017 s | 4 % |

Numba jezgro je ~3× brže od NumPy računice. NumPy pravi više privremenih nizova (maske,
`np.where`, `bincount`), a Numba radi sve u jednom prolazu. Ipak je razlika u ukupnom vremenu
~0,03 s od ~0,4 s, pa se ne vidi. Usko grlo se pomjerilo sa računice na **parsiranje teksta**.
Zato dalja optimizacija računice nema smisla, sljedeći korak je drugi format ulaza (vidi
zaključak).

Zanimljivo je da algoritamska promjena (niz razlika, O(n + dana)) daje NumPy-ju isto što Numba
dobija kompajliranjem naivne petlje O(n · noći).

## 4. Skaliranje pomoću Dask-a

Veći skup podataka: **20 miliona rezervacija, 40 CSV fajlova, ~1,06 GB.** Taj skup se ne
obrađuje zgodno odjednom u memoriji (pandas sa string kolonama zauzima nekoliko GB), pa se
obrađuje po fajlovima kao **map-reduce**:

- *map*: svaki fajl je jedan Dask zadatak koji ga učita i obradi sa `obradi_numpy`,
- *reduce*: djelimični `Rezultat`-i se saberu (`Rezultat.__add__`). Prihod i popunjenost su
  aditivni, pa je zbir tačno jednak rezultatu nad cijelim skupom.

Referenca bez Dask-a je isti NumPy kod, fajl po fajl, u jednom procesu. Dask koristi
`LocalCluster` sa N procesa (`threads_per_worker=1`). Svako mjerenje provjerava da je rezultat
identičan referenci.

> **Napomena o pouzdanosti mjerenja.** Sva mjerenja su rađena sa laptopom na punjaču, ali
> laptop mijenja frekvenciju procesora (turbo, temperatura, pozadinski programi), pa je ista
> konfiguracija jednom izmjerena za 9 s, a drugi put za 18 s. Pouzdano je samo poređenje brojeva
> izmjerenih u istom pokretanju skripte, jedan za drugim.

### Tabela ([`rezultati/dask.csv`](rezultati/dask.csv))

Mašina: Intel i7-1165G7, 4 jezgra / 8 niti.

| Konfiguracija | Vrijeme | Ubrzanje |
|---|---:|---:|
| bez Dask-a (1 proces) | 17.90 s | 1.00× |
| Dask, 1 radnik | 19.74 s | 0.91× |
| Dask, 2 radnika | 11.64 s | 1.54× |
| Dask, 4 radnika | 7.79 s | **2.30×** |
| Dask, 8 radnika | 7.31 s | **2.45×** |
| Dask, 8 niti (threads scheduler) | 19.98 s | 0.90× |

![Grafik Dask skaliranja](rezultati/dask.png)

Ukupno, u odnosu na polaznu funkciju: polazna verzija obrađuje ~1 mil. redova za 13,4 s, pa bi
za 20 mil. trebalo ~270 s (procjena linearnom ekstrapolacijom, nije mjereno). NumPy + Dask sa 8
radnika to radi za **7,3 s, otprilike 37× brže**.

### Šta smo naučili iz mjerenja

- **Prva Dask verzija i pogrešan zaključak.** Prva verzija je koristila
  `dd.read_csv(...).to_delayed()` (posebni zadaci za čitanje i obradu) i u prvom mjerenju dala je
  0,69× sa 1 radnikom i 1,95× sa 8. Pretpostavili smo da je uzrok slanje DataFrame-ova između
  procesa i spojili čitanje i obradu u jedan zadatak (sadašnja `obradi_fajl`). Novo mjerenje je
  dalo 2,45×, pa je izgledalo da je to riješilo problem. Kontrolni eksperiment je pokazao da nije:
  - sa **1 radnikom** nema slanja između procesa, pa taj uzrok tu ne može postojati,
  - bez distribuiranog izvršavanja (`scheduler="sync"`, 8 fajlova) v1 i v2 traju isto
    (3,5 s naspram 3,2 s, a bez Dask-a 3,4 s), pa sam `dask.dataframe` ne usporava,
  - naizmjenično mjerenje v1/v2, po 3 puta, 40 fajlova: sa 4 radnika **8,5 s naspram 8,4 s**, sa
    1 radnikom je v1 čak brža (28 s naspram 37 s).

  Razlika između prvog i drugog mjerenja bila je **šum, a ne posljedica promjene koda**. Pouka:
  jedno mjerenje prije i jedno poslije nije dokaz. Varijante treba mjeriti naizmjenično i više
  puta, u istim uslovima. Sadašnja verzija je zadržana jer je jednostavnija i između procesa šalje
  samo mali `Rezultat` (9 kB umjesto DataFrame-a od ~47 MB). To bi bilo bitno na pravom klasteru
  sa više mašina, ali na jednom laptopu se nije pokazalo mjerljivim.
- **Zašto je 1 radnik sporiji od obrade bez Dask-a (0,91×)?** Ista obrada, ali uz overhead:
  scheduler i radnik su odvojeni procesi koji komuniciraju preko mreže (lokalno), svaki zadatak
  se šalje, prati i vraća, a radnik mora sam da importuje pandas/NumPy/Numba. Na ~40 zadataka po
  ~0,4 s to je par sekundi. Dask se isplati tek kad se posao podijeli na više jezgara.
- **Threads scheduler ne pomaže (0,90×).** `pd.read_csv` i `pd.to_datetime` nad stringovima
  većinu vremena drže Python GIL, pa niti rade jedna po jedna. Provjereno i bez Dask-a: 8 fajlova
  sa `ThreadPoolExecutor` traje 3,18 s sa 1 niti i 3,36 s sa 8 niti. Za ovaj posao trebaju
  procesi (svaki ima svoj GIL).
- **Skaliranje staje na ~4 radnika.** Procesor ima 4 fizička jezgra. Hyper-threading (8 niti)
  dodaje malo, jer dvije niti na istom jezgru dijele iste računske jedinice, a ograničava i
  propusnost memorije/diska.

## Zaključak

1. Profilisanje je pokazalo da problem nije „Python je spor“ uopšte, nego konkretno
   `strptime` po redu i ažuriranje rječnika po noći. Bez profila bi bilo lako optimizovati
   pogrešan dio (npr. računanje cijene, koje je zanemarljivo).
2. Vektorizacija (NumPy) i kompajliranje (Numba) daju **~35× ubrzanje uz bit-identičan rezultat**.
   Promjena algoritma (niz razlika umjesto petlje po noćima) dala je NumPy-ju isto što Numba
   dobija kompajliranjem petlje.
3. Kad je jedno jezgro već optimizovano, Dask donosi još **~2,4×** na 4 jezgra i, što je
   bitnije, omogućava obradu skupa koji ne mora stati u memoriju. Dask nije besplatan: dizajn
   zadataka (šta se šalje između procesa) odlučuje da li će ubrzati ili usporiti.
4. **Sljedeći korak: Parquet umjesto CSV-a.** Posle optimizacije ~90 % vremena odlazi na
   čitanje teksta i parsiranje stringova. Parquet je binarni kolonski format: datumi se čuvaju kao
   datumski tip, tip sobe kao kategorija (rječnik + mali kodovi), a moguće je pročitati samo
   potrebne kolone (bez `id` i `gost`). Izmjereno na jednom fajlu od 500 000 redova, isti rezultat:

   | Ulaz | Veličina | Čitanje | Obrada | Ukupno |
   |---|---:|---:|---:|---:|
   | CSV | 26,5 MB | 0,574 s | 0,260 s | 0,834 s |
   | Parquet, 4 kolone | 4,4 MB | 0,008 s | 0,027 s | 0,035 s |

   To je **~24× brže** i 6× manje na disku. `pd.to_datetime` nad kolonom koja je već datum ne radi
   ništa, a `get_indexer` nad kategorijom radi samo sa malim kodovima. Tada bi usko grlo postala
   sama računica, pa bi se tek onda isplatila Numba, a i Dask bi bolje skalirao jer bi bio manje
   ograničen diskom.
5. **Tačnost:** „isti rezultat na slučajnim podacima“ nije dovoljan. Bug na granici kalendara
   prošao je kroz sve testove poređenja, a našli su ga tek namjenski granični testovi.

## Rad sa AI alatom

Alat: **Claude Code (model Claude Opus 5.5)**, agent u terminalu sa pristupom repozitorijumu.

### Upotrijebljeni upiti

1. *(slika slajda sa zadatkom)* „ovo treba da mi se odradi“: AI je napravio cijeli projekat
   (sporu, NumPy, Numba i Dask verziju, testove, skripte za mjerenje, README).
2. „Objasni mi cProfile izlaz za obradi_sporo: koje je usko grlo i zašto je strptime toliko
   skup?“: dodato objašnjenje kako radi `strptime` i mjerenje 3 166 naspram 79 naspram 131 ns po
   datumu. Ispravljena je i netačna tvrdnja iz prve verzije README-a ("u prosjeku 8 noći", a
   stvarno je 11, i nisu svi `dict.get` pozivi iz petlje po noćima).
3. „Zašto je NumPy verzija sa nizom razlika jednako brza kao Numba petlja? Šta je sada
   najskuplje?“: izmjerena raspodjela vremena (69 % `to_datetime`, Numba jezgro 4 %).
4. „Zašto je prva Dask verzija sa 1 radnikom sporija od obrade bez Dask-a i zašto threads
   scheduler ne pomaže?“: kontrolni eksperiment je pokazao da je **ranije objašnjenje bilo
   pogrešno** (razlika v1/v2 je bila šum mjerenja). README je
   ispravljen, a GIL je dokazan zasebnim mjerenjem sa `ThreadPoolExecutor`.
5. „Provjeri da li testovi zaista dokazuju isti rezultat i da li neki granični slučaj nije
   pokriven.“: dodato 18 testova. **Pronađen je i ispravljen bug** na granici kalendara u sve tri
   verzije (u Numba verziji tihi upis van niza).
6. „Šta bi bio sljedeći korak optimizacije ako je ulaz Parquet umjesto CSV-a?“: izmjereno ~24×
   brže čitanje i obrada, dodato u zaključak.

### Šta je AI uradio, a šta je provjereno

- AI je izabrao pipeline iz vlastitog rada (obrada rezervacija iz mini projekta 1/3), napisao
  sporu, NumPy, Numba i Dask verziju, testove, skripte za mjerenje i ovaj README.
- Sve brojke u tabelama su **izmjerene pokretanjem skripti** na ovoj mašini, ne procijenjene.
  Jedini izuzetak je procjena od ~270 s, koja je eksplicitno označena.
- Tačnost provjeravaju `pytest` (22 testa, uključujući ručno izračunate primjere i granične
  slučajeve) i `assert` jednakosti prije svakog mjerenja.
- Greške uočene i ispravljene tokom rada:
  - `pd.Categorical` sa nepoznatim tipom sobe izbacivao je `Pandas4Warning` (u budućoj verziji
    pandas-a to će biti greška), pa je zamijenjen sa `pd.Index.get_indexer`.
  - AI je prvo dao **pogrešno objašnjenje** za Dask mjerenja (prenos DataFrame-ova između
    procesa). Tek na dodatno pitanje je urađen kontrolni eksperiment koji ga je opovrgao. Pouka:
    AI zaključke iz mjerenja treba tražiti da se dokažu, a ne prihvatiti zato što zvuče uvjerljivo.
  - Granični testovi koje je AI napisao na zahtjev otkrili su bug u kodu koji je isti AI ranije
    napisao.
