"""Scenarij D - Decorator: popust i boravišna taksa se dodaju na postojeću tarifu."""
from tarife import Tarifa


class Popust:
    def __init__(self, tarifa: Tarifa, procenat: float) -> None:
        self._tarifa = tarifa
        self._procenat = procenat

    def cijena(self, broj_noci: int) -> float:
        return self._tarifa.cijena(broj_noci) * (1 - self._procenat / 100)


class BoravisnaTaksa:
    def __init__(self, tarifa: Tarifa, iznos_po_noci: float) -> None:
        self._tarifa = tarifa
        self._iznos_po_noci = iznos_po_noci

    def cijena(self, broj_noci: int) -> float:
        return self._tarifa.cijena(broj_noci) + self._iznos_po_noci * broj_noci
