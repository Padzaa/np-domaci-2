"""Scenarij A - Factory: tarifa se bira po nazivu iz konfiguracione datoteke."""
import json
from pathlib import Path
from typing import Protocol

OSNOVNA_CIJENA_PO_NOCI = 50.0


class Tarifa(Protocol):
    def cijena(self, broj_noci: int) -> float: ...


class StandardnaTarifa:
    def cijena(self, broj_noci: int) -> float:
        return OSNOVNA_CIJENA_PO_NOCI * broj_noci


class SezonskaTarifa:
    """U sezoni je noćenje 30 % skuplje."""

    def cijena(self, broj_noci: int) -> float:
        return OSNOVNA_CIJENA_PO_NOCI * 1.3 * broj_noci


class PromotivnaTarifa:
    """Fiksna promotivna cijena po noći."""

    def cijena(self, broj_noci: int) -> float:
        return 35.0 * broj_noci


class NepoznataTarifa(ValueError):
    pass


_TARIFE: dict[str, type[Tarifa]] = {
    "standardna": StandardnaTarifa,
    "sezonska": SezonskaTarifa,
    "promotivna": PromotivnaTarifa,
}


def napravi_tarifu(naziv: str) -> Tarifa:
    """Fabrika: jedino mjesto koje zna koji naziv odgovara kojoj klasi."""
    klasa = _TARIFE.get(naziv.strip().lower())
    if klasa is None:
        dozvoljene = ", ".join(sorted(_TARIFE))
        raise NepoznataTarifa(f"Nepoznata tarifa '{naziv}'. Dozvoljene tarife: {dozvoljene}")
    return klasa()


def ucitaj_tarifu(putanja: Path) -> Tarifa:
    konfiguracija = json.loads(putanja.read_text(encoding="utf-8"))
    return napravi_tarifu(konfiguracija["tarifa"])
