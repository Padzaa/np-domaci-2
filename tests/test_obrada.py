import pytest

from conftest import MemorijskiIzvor, SnimajuciIzvjestavac, sirova
from rezervacije.servis import ObradaRezervacija


def obradi(*zapisi):
    izvjestavac = SnimajuciIzvjestavac()
    rezultat = ObradaRezervacija(MemorijskiIzvor(list(zapisi)), izvjestavac).obradi()
    return rezultat, izvjestavac


def test_cijena_se_racuna_po_nocima() -> None:
    rezultat, _ = obradi(sirova(tip_sobe="double", datum_od="2026-07-01", datum_do="2026-07-05"))

    assert rezultat.obracunate[0].cijena == 4 * 65.0
    assert rezultat.greske == []


def test_popust_za_sedam_i_vise_noci() -> None:
    rezultat, _ = obradi(sirova(tip_sobe="suite", datum_od="2026-08-01", datum_do="2026-08-08"))

    assert rezultat.obracunate[0].cijena == pytest.approx(7 * 120.0 * 0.9)


@pytest.mark.parametrize(
    ("zapis", "poruka"),
    [
        (sirova(datum_od="2026-08-15", datum_do="2026-08-14"), "datum_do mora biti poslije datum_od"),
        (sirova(datum_od="2026-13-01"), "neispravan datum"),
        (sirova(tip_sobe="penthouse"), "nepoznat tip sobe"),
        (sirova(broj_gostiju="0"), "broj gostiju mora biti pozitivan"),
    ],
)
def test_neispravna_rezervacija_zavrsava_u_greskama(zapis, poruka: str) -> None:
    rezultat, _ = obradi(zapis)

    assert rezultat.obracunate == []
    assert [g.poruka for g in rezultat.greske] == [poruka]


def test_izvjestavac_dobija_rezultat_sa_ukupnim_prihodom() -> None:
    rezultat, izvjestavac = obradi(
        sirova(id="A", tip_sobe="single", datum_od="2026-07-10", datum_do="2026-07-12"),
        sirova(id="B", tip_sobe="double", datum_od="2026-07-01", datum_do="2026-07-05"),
        sirova(id="C", tip_sobe="penthouse"),
    )

    assert izvjestavac.primljeni == [rezultat]
    assert rezultat.ukupan_prihod == 2 * 40.0 + 4 * 65.0
    assert [g.id_rezervacije for g in rezultat.greske] == ["C"]
