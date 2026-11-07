"""Domenski modeli - čisti podaci, bez I/O logike."""
from dataclasses import dataclass, field
from datetime import date
from enum import Enum


class TipSobe(str, Enum):
    SINGLE = "single"
    DOUBLE = "double"
    SUITE = "suite"


@dataclass(frozen=True)
class SirovaRezervacija:
    """Rezervacija onako kako dolazi iz izvora podataka (sve su stringovi)."""

    id: str
    gost: str
    tip_sobe: str
    datum_od: str
    datum_do: str
    broj_gostiju: str


@dataclass(frozen=True)
class Rezervacija:
    """Validirana rezervacija sa ispravnim tipovima."""

    id: str
    gost: str
    tip_sobe: TipSobe
    datum_od: date
    datum_do: date
    broj_gostiju: int

    @property
    def broj_noci(self) -> int:
        return (self.datum_do - self.datum_od).days


@dataclass(frozen=True)
class ObracunataRezervacija:
    rezervacija: Rezervacija
    cijena: float


@dataclass(frozen=True)
class GreskaValidacije:
    id_rezervacije: str
    poruka: str


@dataclass
class RezultatObrade:
    obracunate: list[ObracunataRezervacija] = field(default_factory=list)
    greske: list[GreskaValidacije] = field(default_factory=list)

    @property
    def ukupan_prihod(self) -> float:
        return round(sum(o.cijena for o in self.obracunate), 2)
