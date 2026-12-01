"""Konstante i model rezultata koje dijele sve varijante obrade.

Cijene se čuvaju u centima (cijeli brojevi) da bi rezultat svih varijanti bio
bit-za-bit isti: popust 10% na cijenu u centima je uvijek cijeli broj.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date

import numpy as np

TIPOVI_SOBA: tuple[str, ...] = ("single", "double", "suite")
CIJENA_PO_NOCI_CENTI: dict[str, int] = {"single": 4000, "double": 6500, "suite": 12000}
CIJENE_NIZ = np.array([CIJENA_PO_NOCI_CENTI[t] for t in TIPOVI_SOBA], dtype=np.int64)
NOCI_ZA_POPUST = 7  # 7+ noći -> 10% popusta (pravilo iz mini projekta 1)

# Kalendar za koji se računa dnevna popunjenost (broj zauzetih soba po noći).
KALENDAR_OD = date(2024, 1, 1)
KALENDAR_DO = date(2027, 1, 1)  # isključivo
BROJ_DANA = (KALENDAR_DO - KALENDAR_OD).days
KALENDAR_OD_NP = np.datetime64(KALENDAR_OD.isoformat(), "D")


@dataclass(frozen=True)
class Rezultat:
    prihod_centi: np.ndarray  # oblik (3,), prihod po tipu sobe, redoslijed kao TIPOVI_SOBA
    popunjenost: np.ndarray  # oblik (BROJ_DANA,), broj zauzetih soba za svaku noć
    validnih: int
    odbijenih: int

    def __add__(self, drugi: Rezultat) -> Rezultat:
        """Spajanje djelimičnih rezultata (koristi Dask redukcija)."""
        return Rezultat(
            self.prihod_centi + drugi.prihod_centi,
            self.popunjenost + drugi.popunjenost,
            self.validnih + drugi.validnih,
            self.odbijenih + drugi.odbijenih,
        )

    def isti_kao(self, drugi: Rezultat) -> bool:
        return (
            np.array_equal(self.prihod_centi, drugi.prihod_centi)
            and np.array_equal(self.popunjenost, drugi.popunjenost)
            and self.validnih == drugi.validnih
            and self.odbijenih == drugi.odbijenih
        )

    def sazetak(self) -> str:
        prihod = ", ".join(
            f"{t}={c / 100:,.2f} EUR" for t, c in zip(TIPOVI_SOBA, self.prihod_centi, strict=True)
        )
        return (
            f"validnih={self.validnih:,} odbijenih={self.odbijenih:,} | {prihod} | "
            f"max popunjenost={int(self.popunjenost.max()):,}"
        )
