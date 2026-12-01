"""Ubrzane verzije: vektorizovano (NumPy) i kompajlirano (Numba)."""

from __future__ import annotations

import numpy as np
import pandas as pd
from numba import njit

from obrada.zajednicko import BROJ_DANA, CIJENE_NIZ, KALENDAR_OD_NP, NOCI_ZA_POPUST, \
    TIPOVI_SOBA, Rezultat


def pripremi_kolone(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Stringovi -> cijeli brojevi: dan od početka kalendara i kod tipa sobe (-1 = nepoznat)."""
    od = (pd.to_datetime(df["datum_od"], format="%Y-%m-%d").to_numpy("datetime64[D]")
          - KALENDAR_OD_NP).astype(np.int64)
    do = (pd.to_datetime(df["datum_do"], format="%Y-%m-%d").to_numpy("datetime64[D]")
          - KALENDAR_OD_NP).astype(np.int64)
    kod = pd.Index(TIPOVI_SOBA).get_indexer(df["tip_sobe"]).astype(np.int64)
    return od, do, kod, df["broj_gostiju"].to_numpy(np.int64)


def obradi_numpy(df: pd.DataFrame) -> Rezultat:
    od, do, kod, gosti = pripremi_kolone(df)
    validna = (do > od) & (gosti > 0) & (kod >= 0)
    od, do, kod = od[validna], do[validna], kod[validna]

    noci = do - od
    cijena = CIJENE_NIZ[kod] * noci
    cijena = np.where(noci >= NOCI_ZA_POPUST, cijena * 9 // 10, cijena)
    prihod = np.zeros(len(TIPOVI_SOBA), dtype=np.int64)
    np.add.at(prihod, kod, cijena)

    # Niz razlika: +1 na dan dolaska, -1 na dan odlaska, kumulativna suma = zauzetost.
    # Boravci se odsijecaju na granice kalendara (prihod se i dalje broji za cijeli boravak).
    razlike = (np.bincount(np.clip(od, 0, BROJ_DANA), minlength=BROJ_DANA + 1)
               - np.bincount(np.clip(do, 0, BROJ_DANA), minlength=BROJ_DANA + 1))
    popunjenost = np.cumsum(razlike)[:BROJ_DANA].astype(np.int64)

    validnih = int(validna.sum())
    return Rezultat(prihod, popunjenost, validnih, len(validna) - validnih)


@njit(cache=True)
def _jezgro_numba(od, do, kod, gosti, cijene, broj_dana, prag_popusta):
    prihod = np.zeros(cijene.shape[0], dtype=np.int64)
    popunjenost = np.zeros(broj_dana, dtype=np.int64)
    validnih = 0
    for i in range(od.shape[0]):
        if do[i] <= od[i] or gosti[i] <= 0 or kod[i] < 0:
            continue
        noci = do[i] - od[i]
        cijena = cijene[kod[i]] * noci
        if noci >= prag_popusta:
            cijena = cijena * 9 // 10
        prihod[kod[i]] += cijena
        # Numba ne provjerava granice niza: bez odsijecanja bi pisala van memorije niza.
        for dan in range(max(od[i], 0), min(do[i], broj_dana)):
            popunjenost[dan] += 1
        validnih += 1
    return prihod, popunjenost, validnih


def obradi_numba(df: pd.DataFrame) -> Rezultat:
    od, do, kod, gosti = pripremi_kolone(df)
    prihod, popunjenost, validnih = _jezgro_numba(od, do, kod, gosti, CIJENE_NIZ, BROJ_DANA,
                                                  NOCI_ZA_POPUST)
    return Rezultat(prihod, popunjenost, int(validnih), len(od) - int(validnih))
