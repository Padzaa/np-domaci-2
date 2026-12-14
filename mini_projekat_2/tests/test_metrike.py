import pytest

from ml_okvir import F1, Odziv, Preciznost, Tacnost

Y_STVARNO = [0, 0, 1, 1]
Y_PREDVIDJENO = [0, 1, 1, 1]


@pytest.mark.parametrize(
    ("metrika", "ocekivano"),
    [
        (Tacnost(), 0.75),
        # klasa 0: P=1, R=0.5; klasa 1: P=2/3, R=1 → makro prosjek
        (Preciznost(), (1 + 2 / 3) / 2),
        (Odziv(), (0.5 + 1) / 2),
        (F1(), (2 / 3 + 0.8) / 2),
    ],
)
def test_metrika_racuna_tacnu_vrijednost(metrika, ocekivano):
    assert metrika.izracunaj(Y_STVARNO, Y_PREDVIDJENO) == pytest.approx(ocekivano)


def test_savrsena_predikcija_daje_jedinicu_za_sve_metrike(metrike):
    y = [0, 1, 2, 2, 1, 0]
    assert all(m.izracunaj(y, y) == 1.0 for m in metrike)


def test_metrike_imaju_jedinstvena_imena(metrike):
    imena = [m.ime for m in metrike]
    assert len(imena) == len(set(imena))
