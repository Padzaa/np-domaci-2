"""Sve optimizovane varijante moraju dati ISTI rezultat kao polazna funkcija."""

import pandas as pd
import pytest

from obrada.brzo import obradi_numba, obradi_numpy
from obrada.podaci import generisi, snimi_particije
from obrada.skaliranje import obradi_dask
from obrada.sporo import obradi_sporo


@pytest.fixture(scope="module")
def df():
    return generisi(50_000, seed=7)


@pytest.mark.parametrize("funkcija", [obradi_numpy, obradi_numba])
def test_ista_kao_spora(df, funkcija):
    assert funkcija(df).isti_kao(obradi_sporo(df))


def test_pravila_na_malom_primjeru():
    df = pd.DataFrame({
        "tip_sobe": ["single", "suite", "double", "apartman", "double"],
        "datum_od": ["2026-07-01", "2026-08-01", "2026-08-15", "2026-07-01", "2026-07-02"],
        "datum_do": ["2026-07-03", "2026-08-08", "2026-08-14", "2026-07-02", "2026-07-03"],
        "broj_gostiju": [1, 3, 2, 2, 0],
    })
    for funkcija in (obradi_sporo, obradi_numpy, obradi_numba):
        r = funkcija(df)
        assert r.validnih == 2 and r.odbijenih == 3
        # single 2 noći = 80 EUR, suite 7 noći = 840 EUR - 10% = 756 EUR
        assert r.prihod_centi.tolist() == [8000, 0, 75600]
        assert r.popunjenost.sum() == 2 + 7


def test_dask_isti_kao_jedan_proces(tmp_path):
    fajlovi = snimi_particije(tmp_path, ukupno=30_000, po_fajlu=10_000)
    cijeli = pd.concat([pd.read_csv(f) for f in fajlovi], ignore_index=True)
    assert obradi_dask(fajlovi).isti_kao(obradi_sporo(cijeli))


VARIJANTE = [obradi_sporo, obradi_numpy, obradi_numba]


def _df(redovi):
    return pd.DataFrame(redovi, columns=["tip_sobe", "datum_od", "datum_do", "broj_gostiju"])


@pytest.mark.parametrize("funkcija", VARIJANTE)
def test_prag_popusta_6_i_7_noci(funkcija):
    r = funkcija(_df([("double", "2026-07-01", "2026-07-07", 2),    # 6 noći, bez popusta
                      ("double", "2026-07-01", "2026-07-08", 2)]))  # 7 noći, -10 %
    assert r.prihod_centi.tolist() == [0, 6 * 6500 + 7 * 6500 * 9 // 10, 0]


@pytest.mark.parametrize("funkcija", VARIJANTE)
def test_isti_dan_dolaska_i_odlaska_se_odbija(funkcija):
    r = funkcija(_df([("single", "2026-07-01", "2026-07-01", 1)]))
    assert (r.validnih, r.odbijenih) == (0, 1)


@pytest.mark.parametrize("funkcija", VARIJANTE)
def test_prazan_ulaz(funkcija):
    r = funkcija(_df([]).astype({"broj_gostiju": "int64"}))
    assert (r.validnih, r.odbijenih) == (0, 0)
    assert r.prihod_centi.sum() == 0 and r.popunjenost.sum() == 0


@pytest.mark.parametrize("funkcija", VARIJANTE)
def test_boravak_preko_granice_kalendara(funkcija):
    # 2023-12-30 -> 2024-01-02: u kalendaru su samo noći 1.1.; 2026-12-30 -> 2027-01-03: 30. i 31.12.
    r = funkcija(_df([("single", "2023-12-30", "2024-01-02", 1),
                      ("single", "2026-12-30", "2027-01-03", 1)]))
    assert r.validnih == 2
    assert r.prihod_centi[0] == 3 * 4000 + 4 * 4000  # prihod se broji za cijeli boravak
    assert r.popunjenost.sum() == 1 + 2
    assert r.popunjenost[0] == 1 and r.popunjenost[1] == 0
    assert r.popunjenost[-1] == r.popunjenost[-2] == 1


@pytest.mark.parametrize("funkcija", [obradi_numpy, obradi_numba])
@pytest.mark.parametrize("seed", [1, 2, 3])
def test_vise_slucajnih_skupova(funkcija, seed):
    df = generisi(5_000, seed=seed)
    assert funkcija(df).isti_kao(obradi_sporo(df))
