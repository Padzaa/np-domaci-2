import pytest

from dodaci import BoravisnaTaksa, Popust
from tarife import (
    NepoznataTarifa,
    PromotivnaTarifa,
    SezonskaTarifa,
    StandardnaTarifa,
    napravi_tarifu,
    ucitaj_tarifu,
)


@pytest.mark.parametrize(
    ("naziv", "klasa"),
    [("standardna", StandardnaTarifa), ("sezonska", SezonskaTarifa), ("promotivna", PromotivnaTarifa)],
)
def test_fabrika_vraca_tarifu_po_nazivu(naziv, klasa) -> None:
    assert isinstance(napravi_tarifu(naziv), klasa)


def test_nepoznat_naziv_tarife_izaziva_jasnu_gresku() -> None:
    with pytest.raises(NepoznataTarifa, match=r"Nepoznata tarifa 'zimska'.*promotivna, sezonska, standardna"):
        napravi_tarifu("zimska")


def test_tarifa_se_ucitava_iz_konfiguracije(tmp_path) -> None:
    fajl = tmp_path / "tarifa.json"
    fajl.write_text('{"tarifa": "promotivna"}', encoding="utf-8")

    assert isinstance(ucitaj_tarifu(fajl), PromotivnaTarifa)


def test_nepoznata_tarifa_u_konfiguraciji(tmp_path) -> None:
    fajl = tmp_path / "tarifa.json"
    fajl.write_text('{"tarifa": "nepostojeca"}', encoding="utf-8")

    with pytest.raises(NepoznataTarifa):
        ucitaj_tarifu(fajl)


def test_redoslijed_dekoratora_mijenja_cijenu() -> None:
    tarifa = StandardnaTarifa()  # 50 EUR/noć -> 2 noći = 100 EUR

    assert BoravisnaTaksa(Popust(tarifa, 10), 2).cijena(2) == pytest.approx(94.0)  # 90 + 4
    assert Popust(BoravisnaTaksa(tarifa, 2), 10).cijena(2) == pytest.approx(93.6)  # (100 + 4) * 0.9
