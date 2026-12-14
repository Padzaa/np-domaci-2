import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier

from ml_okvir import ModelFactory


@pytest.mark.parametrize(
    ("ime", "klasa"),
    [
        ("linearni", LogisticRegression),
        ("stablo", DecisionTreeClassifier),
        ("knn", KNeighborsClassifier),
    ],
)
def test_factory_pravi_odgovarajuci_model(ime, klasa):
    assert isinstance(ModelFactory.napravi(ime), klasa)


def test_factory_vraca_novu_instancu_pri_svakom_pozivu():
    assert ModelFactory.napravi("knn") is not ModelFactory.napravi("knn")


def test_factory_prosljedjuje_parametre():
    model = ModelFactory.napravi("knn", n_neighbors=7)
    assert model.n_neighbors == 7


def test_nepoznat_model_daje_jasnu_gresku():
    with pytest.raises(ValueError, match="Nepoznat model 'svm'.*knn, linearni, stablo"):
        ModelFactory.napravi("svm")


def test_registracija_novog_modela_bez_izmjene_factory_klase():
    class Konstantni:
        def fit(self, X, y):
            return self

        def predict(self, X):
            return [0] * len(X)

    ModelFactory.registruj("konstantni")(Konstantni)
    try:
        assert "konstantni" in ModelFactory.dostupni()
        assert isinstance(ModelFactory.napravi("konstantni"), Konstantni)
        with pytest.raises(ValueError, match="već registrovan"):
            ModelFactory.registruj("konstantni")(Konstantni)
    finally:
        ModelFactory.odjavi("konstantni")
