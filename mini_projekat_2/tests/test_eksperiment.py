import pytest
from sklearn.datasets import load_iris

from ml_okvir import Eksperiment, IrisEksperiment, Tacnost


@pytest.mark.parametrize("ime_modela", ["linearni", "stablo", "knn"])
def test_svi_modeli_dobro_klasifikuju_iris(ime_modela, metrike):
    rezultat = IrisEksperiment(ime_modela, metrike).pokreni()

    assert rezultat.model == ime_modela
    assert set(rezultat.metrike) == {"tacnost", "preciznost", "odziv", "f1"}
    assert rezultat.metrike["tacnost"] > 0.85


def test_template_method_izvrsava_korake_redom(istorija):
    pozivi = []

    class Spijun(Eksperiment):
        def ucitaj_podatke(self):
            pozivi.append("ucitaj")
            return load_iris(return_X_y=True)

        def pripremi(self, X_trening, X_test):
            pozivi.append("pripremi")
            return X_trening, X_test

    eksperiment = Spijun("stablo", [Tacnost()])
    eksperiment.dodaj(istorija)
    eksperiment.pokreni()

    assert pozivi == ["ucitaj", "pripremi"]
    assert istorija.imena() == [
        "pocetak",
        "trening_zavrsen",
        "vrijeme",  # treniraj
        "metrika",
        "vrijeme",  # evaluiraj
        "kraj",
    ]
    koraci = [p["korak"] for d, p in istorija.dogadjaji if d == "vrijeme"]
    assert koraci == ["treniraj", "evaluiraj"]


def test_podjela_je_stratifikovana_i_poštuje_test_udio():
    eksperiment = IrisEksperiment("knn", [Tacnost()], test_udio=0.2)
    X, y = eksperiment.ucitaj_podatke()
    _, X_test, _, y_test = eksperiment.podijeli(X, y)

    assert len(X_test) == 30
    assert sorted(y_test.tolist().count(k) for k in range(3)) == [10, 10, 10]


def test_isti_seed_daje_iste_rezultate(metrike):
    prvi = IrisEksperiment("stablo", metrike, seed=7).pokreni()
    drugi = IrisEksperiment("stablo", metrike, seed=7).pokreni()
    assert prvi == drugi


def test_parametri_modela_stizu_do_factory():
    rezultat = IrisEksperiment("knn", [Tacnost()], n_neighbors=1).pokreni()
    assert 0 < rezultat.metrike["tacnost"] <= 1


@pytest.mark.parametrize(
    ("kwargs", "poruka"),
    [
        ({"test_udio": 0}, "test_udio"),
        ({"test_udio": 1.5}, "test_udio"),
        ({"metrike": []}, "bar jedna metrika"),
    ],
)
def test_neispravna_konfiguracija_se_odbija(kwargs, poruka):
    argumenti = {"ime_modela": "knn", "metrike": [Tacnost()], **kwargs}
    with pytest.raises(ValueError, match=poruka):
        IrisEksperiment(**argumenti)


def test_nepoznat_model_pada_prije_treninga(istorija):
    eksperiment = IrisEksperiment("svm", [Tacnost()])
    eksperiment.dodaj(istorija)
    with pytest.raises(ValueError, match="Nepoznat model"):
        eksperiment.pokreni()
    assert "trening_zavrsen" not in istorija.imena()
