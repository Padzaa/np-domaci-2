"""Cjenovnik hotela i obračun iznosa - čiste funkcije, bez I/O."""
from enum import StrEnum


class TipSobe(StrEnum):
    SINGLE = "single"
    DOUBLE = "double"
    SUITE = "suite"


CIJENE_PO_NOCI: dict[TipSobe, float] = {
    TipSobe.SINGLE: 40.0,
    TipSobe.DOUBLE: 65.0,
    TipSobe.SUITE: 120.0,
}
KAPACITET: dict[TipSobe, int] = {
    TipSobe.SINGLE: 1,
    TipSobe.DOUBLE: 2,
    TipSobe.SUITE: 4,
}
MAKS_NOCI = 30
PRAG_NOCI_ZA_POPUST = 7
POPUST_ZA_DUZI_BORAVAK = 0.10


def iznos(noci: int, cijena_noci: float, popust: float = 0.0) -> float:
    """Iznos boravka umanjen za popust (0.0 do 1.0), zaokružen na dvije decimale."""
    return round(noci * cijena_noci * (1 - popust), 2)


def popust_za_boravak(noci: int) -> float:
    return POPUST_ZA_DUZI_BORAVAK if noci >= PRAG_NOCI_ZA_POPUST else 0.0
