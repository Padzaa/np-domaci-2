import logging
import time

from ml_okvir import IstorijaPosmatrac, Subjekt, mjeri_vrijeme


def test_svi_posmatraci_dobijaju_dogadjaj(istorija):
    druga = IstorijaPosmatrac()
    subjekt = Subjekt()
    subjekt.dodaj(istorija)
    subjekt.dodaj(druga)

    subjekt.obavijesti("pocetak", model="knn")

    assert istorija.dogadjaji == [("pocetak", {"model": "knn"})]
    assert druga.dogadjaji == istorija.dogadjaji


def test_uklonjen_posmatrac_ne_dobija_dogadjaje(istorija):
    subjekt = Subjekt()
    subjekt.dodaj(istorija)
    subjekt.dodaj(istorija)  # dupla prijava se ignoriše
    subjekt.obavijesti("a")
    subjekt.ukloni(istorija)
    subjekt.obavijesti("b")

    assert istorija.imena() == ["a"]


def test_dekorator_salje_trajanje_posmatracima(istorija):
    class Posao(Subjekt):
        @mjeri_vrijeme
        def radi(self, x):
            time.sleep(0.01)
            return x * 2

    posao = Posao()
    posao.dodaj(istorija)

    assert posao.radi(21) == 42
    [(dogadjaj, podaci)] = istorija.dogadjaji
    assert dogadjaj == "vrijeme"
    assert podaci["korak"] == "radi"
    assert podaci["sekunde"] >= 0.01


def test_dekorator_cuva_ime_i_loguje_obicnu_funkciju(caplog):
    @mjeri_vrijeme
    def saberi(a, b):
        """Sabira dva broja."""
        return a + b

    with caplog.at_level(logging.INFO):
        assert saberi(2, 3) == 5

    assert saberi.__name__ == "saberi"
    assert saberi.__doc__ == "Sabira dva broja."
    assert "saberi je trajala" in caplog.text
