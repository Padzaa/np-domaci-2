"""Zamjenske (fake) implementacije protokola - testovi ne diraju fajl sistem."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from rezervacije.modeli import RezultatObrade, SirovaRezervacija  # noqa: E402


class MemorijskiIzvor:
    """Zamjenski izvor podataka: vraća unaprijed zadate rezervacije iz memorije."""

    def __init__(self, rezervacije: list[SirovaRezervacija]) -> None:
        self._rezervacije = rezervacije

    def ucitaj(self) -> list[SirovaRezervacija]:
        return self._rezervacije


class SnimajuciIzvjestavac:
    """Zamjenski izvještavač: pamti šta je dobio, da bi test mogao provjeriti."""

    def __init__(self) -> None:
        self.primljeni: list[RezultatObrade] = []

    def izvjesti(self, rezultat: RezultatObrade) -> None:
        self.primljeni.append(rezultat)


def sirova(
    id: str = "T1",
    tip_sobe: str = "double",
    datum_od: str = "2026-07-01",
    datum_do: str = "2026-07-03",
    broj_gostiju: str = "2",
) -> SirovaRezervacija:
    return SirovaRezervacija(id, "Test Gost", tip_sobe, datum_od, datum_do, broj_gostiju)
