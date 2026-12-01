"""Polazna (spora) verzija: red po red, kao u monolitu iz mini projekta 1."""

from __future__ import annotations

from datetime import datetime, timedelta

import numpy as np
import pandas as pd

from obrada.zajednicko import (
    BROJ_DANA,
    CIJENA_PO_NOCI_CENTI,
    KALENDAR_DO,
    KALENDAR_OD,
    NOCI_ZA_POPUST,
    TIPOVI_SOBA,
    Rezultat,
)


def obradi_sporo(df: pd.DataFrame) -> Rezultat:
    prihod = dict.fromkeys(TIPOVI_SOBA, 0)
    popunjenost: dict = {}
    validnih = odbijenih = 0

    for tip, od_s, do_s, gosti in zip(
        df["tip_sobe"].tolist(), df["datum_od"].tolist(),
        df["datum_do"].tolist(), df["broj_gostiju"].tolist(), strict=True,
    ):
        od = datetime.strptime(od_s, "%Y-%m-%d").date()
        do = datetime.strptime(do_s, "%Y-%m-%d").date()
        if do <= od or gosti <= 0 or tip not in CIJENA_PO_NOCI_CENTI:
            odbijenih += 1
            continue

        noci = (do - od).days
        cijena = CIJENA_PO_NOCI_CENTI[tip] * noci
        if noci >= NOCI_ZA_POPUST:
            cijena = cijena * 9 // 10
        prihod[tip] += cijena

        dan = od
        while dan < do:  # svaka noć boravka zauzima jednu sobu
            popunjenost[dan] = popunjenost.get(dan, 0) + 1
            dan += timedelta(days=1)
        validnih += 1

    niz = np.zeros(BROJ_DANA, dtype=np.int64)
    for dan, broj in popunjenost.items():
        if KALENDAR_OD <= dan < KALENDAR_DO:  # popunjenost se prati samo unutar kalendara
            niz[(dan - KALENDAR_OD).days] = broj
    return Rezultat(np.array([prihod[t] for t in TIPOVI_SOBA], dtype=np.int64),
                    niz, validnih, odbijenih)
