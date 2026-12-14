"""Template Method šablon: fiksan tok eksperimenta sa koracima koje podklase prilagođavaju."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Any, final

from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

from ml_okvir.dekoratori import mjeri_vrijeme
from ml_okvir.metrike import Metrika
from ml_okvir.modeli import Klasifikator, ModelFactory
from ml_okvir.posmatraci import Subjekt


@dataclass(frozen=True)
class Rezultat:
    model: str
    metrike: dict[str, float]


class Eksperiment(Subjekt, ABC):
    """Osnova svakog eksperimenta. Tok je definisan u `pokreni` i ne mijenja se u podklasama."""

    def __init__(
        self,
        ime_modela: str,
        metrike: Sequence[Metrika],
        test_udio: float = 0.3,
        seed: int = 42,
        **parametri_modela: Any,
    ) -> None:
        super().__init__()
        if not 0 < test_udio < 1:
            raise ValueError("test_udio mora biti između 0 i 1")
        if not metrike:
            raise ValueError("Potrebna je bar jedna metrika")
        self.ime_modela = ime_modela
        self.metrike = list(metrike)
        self.test_udio = test_udio
        self.seed = seed
        self.parametri_modela = parametri_modela

    @final
    def pokreni(self) -> Rezultat:
        """Template method: učitaj → podijeli → pripremi → napravi model → treniraj → evaluiraj."""
        self.obavijesti("pocetak", model=self.ime_modela)
        X, y = self.ucitaj_podatke()
        X_trening, X_test, y_trening, y_test = self.podijeli(X, y)
        X_trening, X_test = self.pripremi(X_trening, X_test)
        model = ModelFactory.napravi(self.ime_modela, **self.parametri_modela)
        self.treniraj(model, X_trening, y_trening)
        rezultati = self.evaluiraj(model, X_test, y_test)
        self.obavijesti("kraj", model=self.ime_modela)
        return Rezultat(model=self.ime_modela, metrike=rezultati)

    @abstractmethod
    def ucitaj_podatke(self) -> tuple[Any, Any]:
        """Vraća (X, y)."""

    def podijeli(self, X: Any, y: Any) -> tuple[Any, Any, Any, Any]:
        podjela: tuple[Any, Any, Any, Any] = tuple(
            train_test_split(X, y, test_size=self.test_udio, random_state=self.seed, stratify=y)
        )
        return podjela

    def pripremi(self, X_trening: Any, X_test: Any) -> tuple[Any, Any]:
        """Hook: podrazumijevano bez obrade."""
        return X_trening, X_test

    @mjeri_vrijeme
    def treniraj(self, model: Klasifikator, X: Any, y: Any) -> None:
        model.fit(X, y)
        self.obavijesti("trening_zavrsen", model=self.ime_modela, broj_primjera=len(y))

    @mjeri_vrijeme
    def evaluiraj(self, model: Klasifikator, X: Any, y: Any) -> dict[str, float]:
        predikcije = model.predict(X)
        rezultati: dict[str, float] = {}
        for metrika in self.metrike:
            vrijednost = metrika.izracunaj(y, predikcije)
            rezultati[metrika.ime] = vrijednost
            self.obavijesti("metrika", ime=metrika.ime, vrijednost=vrijednost)
        return rezultati


class IrisEksperiment(Eksperiment):
    """Eksperiment na skupu iris uz standardizaciju obilježja (bitno za kNN i linearni model)."""

    def ucitaj_podatke(self) -> tuple[Any, Any]:
        X, y = load_iris(return_X_y=True)
        return X, y

    def pripremi(self, X_trening: Any, X_test: Any) -> tuple[Any, Any]:
        skaler = StandardScaler().fit(X_trening)  # fit samo na treningu, da test ne "procuri"
        return skaler.transform(X_trening), skaler.transform(X_test)
