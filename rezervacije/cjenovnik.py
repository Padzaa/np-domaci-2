"""Obračun cijene - jedina odgovornost: pravila određivanja cijene."""
from rezervacije.modeli import Rezervacija, TipSobe

CIJENE_PO_NOCI: dict[TipSobe, float] = {
    TipSobe.SINGLE: 40.0,
    TipSobe.DOUBLE: 65.0,
    TipSobe.SUITE: 120.0,
}
PRAG_NOCI_ZA_POPUST = 7
POPUST = 0.10


def izracunaj_cijenu(rezervacija: Rezervacija) -> float:
    noci = rezervacija.broj_noci
    cijena = CIJENE_PO_NOCI[rezervacija.tip_sobe] * noci
    if noci >= PRAG_NOCI_ZA_POPUST:
        cijena *= 1 - POPUST
    return round(cijena, 2)
