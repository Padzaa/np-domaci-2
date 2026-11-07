"""Apstrakcije (Protocol) od kojih zavisi poslovna logika - princip D (Dependency Inversion)."""
from typing import Iterable, Protocol

from rezervacije.modeli import RezultatObrade, SirovaRezervacija


class IzvorRezervacija(Protocol):
    def ucitaj(self) -> Iterable[SirovaRezervacija]: ...


class Izvjestavac(Protocol):
    def izvjesti(self, rezultat: RezultatObrade) -> None: ...
