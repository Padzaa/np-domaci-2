"""Generisanje sintetičkih rezervacija u formatu data/rezervacije.csv iz mini projekta 1."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from obrada.zajednicko import KALENDAR_OD_NP

KOLONE = ["id", "gost", "tip_sobe", "datum_od", "datum_do", "broj_gostiju"]
DTIPOVI = {"id": str, "gost": str, "tip_sobe": str, "datum_od": str, "datum_do": str,
           "broj_gostiju": np.int64}


def generisi(n: int, seed: int = 42) -> pd.DataFrame:
    """n rezervacija sa ~4% namjerno neispravnih zapisa (kao u stvarnim podacima)."""
    rng = np.random.default_rng(seed)
    od = KALENDAR_OD_NP + rng.integers(0, 1065, n)  # dolazak do kraja nov 2026
    noci = rng.integers(1, 22, n)  # 1..21 noć
    noci[rng.random(n) < 0.02] *= -1  # datum_do prije datum_od
    tip = rng.choice(np.array(["single", "double", "suite", "apartman"]), n,
                     p=[0.35, 0.45, 0.19, 0.01])
    gosti = rng.integers(1, 5, n)
    gosti[rng.random(n) < 0.01] = 0
    return pd.DataFrame({
        "id": np.char.add("R", np.arange(n).astype(str)),
        "gost": rng.choice(np.array(["Marko Marković", "Ana Anić", "Petar Petrović",
                                     "Jelena Jovanović", "Ivana Ivić"]), n),
        "tip_sobe": tip,
        "datum_od": od.astype(str),
        "datum_do": (od + noci).astype(str),
        "broj_gostiju": gosti,
    })


def ucitaj_csv(putanja: str | Path) -> pd.DataFrame:
    return pd.read_csv(putanja, dtype=DTIPOVI)


def snimi_particije(direktorijum: Path, ukupno: int, po_fajlu: int) -> list[Path]:
    """Veliki skup podataka kao više CSV fajlova (Dask svaki čita kao particiju)."""
    direktorijum.mkdir(parents=True, exist_ok=True)
    fajlovi = []
    for i, pocetak in enumerate(range(0, ukupno, po_fajlu)):
        fajl = direktorijum / f"rezervacije_{i:03d}.csv"
        if not fajl.exists():
            generisi(min(po_fajlu, ukupno - pocetak), seed=1000 + i).to_csv(fajl, index=False)
        fajlovi.append(fajl)
    return fajlovi
