import pytest

from cijene import NepoznatObracun, izaberi_obracun
from obavjestenja import MonitorTacnosti


def napravi_monitor():
    primljeno: list[str] = []
    monitor = MonitorTacnosti(prag=0.85)
    monitor.pretplati(primljeno.append)
    monitor.pretplati(primljeno.append)
    return monitor, primljeno


def test_svi_pretplatnici_dobijaju_obavjestenje_ispod_praga() -> None:
    monitor, primljeno = napravi_monitor()

    monitor.prijavi_tacnost("m1", 0.70)

    assert len(primljeno) == 2
    assert "m1" in primljeno[0] and "70%" in primljeno[0]


def test_nema_obavjestenja_iznad_praga() -> None:
    monitor, primljeno = napravi_monitor()

    monitor.prijavi_tacnost("m1", 0.90)

    assert primljeno == []


@pytest.mark.parametrize(
    ("naziv", "ocekivano"),
    [("standardna", 100.0), ("studentska", 80.0), ("akcijska", 70.0), ("vip", 85.0)],
)
def test_obracun_po_nazivu(naziv: str, ocekivano: float) -> None:
    assert izaberi_obracun(naziv)(100.0) == ocekivano


def test_nepoznat_obracun_izaziva_jasnu_gresku() -> None:
    with pytest.raises(NepoznatObracun, match="Nepoznat obračun 'zlatni'"):
        izaberi_obracun("zlatni")
