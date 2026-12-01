"""Skaliranje na veći skup podataka pomoću Dask-a (map-reduce).

Svaki CSV fajl je jedan Dask zadatak koji ga i učita i obradi NumPy funkcijom, pa se
između procesa šalje samo mali djelimični Rezultat (3 + 1096 brojeva), a ne DataFrame
od 500 000 redova. Djelimični rezultati se zatim saberu.
"""

from __future__ import annotations

from collections.abc import Sequence
from functools import reduce
from operator import add
from pathlib import Path

import dask

from obrada.brzo import obradi_numpy
from obrada.podaci import ucitaj_csv
from obrada.zajednicko import Rezultat


def obradi_fajl(fajl: Path) -> Rezultat:
    return obradi_numpy(ucitaj_csv(fajl))


def obradi_dask(fajlovi: Sequence[Path]) -> Rezultat:
    djelimicni = [dask.delayed(obradi_fajl)(f) for f in fajlovi]
    (ukupno,) = dask.compute(dask.delayed(reduce)(add, djelimicni))
    return ukupno
