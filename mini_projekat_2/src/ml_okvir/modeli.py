"""Factory šablon: pravljenje modela po imenu, bez poznavanja konkretnih klasa."""

from collections.abc import Callable
from typing import Any, Protocol

from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier


class Klasifikator(Protocol):
    """Ono što okvir očekuje od modela (scikit-learn klasifikatori ovo zadovoljavaju)."""

    def fit(self, X: Any, y: Any) -> Any: ...

    def predict(self, X: Any) -> Any: ...


Konstruktor = Callable[..., Klasifikator]


class ModelFactory:
    """Pravi modele po imenu. Novi model se dodaje registracijom, bez izmjene postojećeg koda."""

    _registar: dict[str, Konstruktor] = {}

    @classmethod
    def registruj(cls, ime: str) -> Callable[[Konstruktor], Konstruktor]:
        """Dekorator koji registruje konstruktor modela pod datim imenom."""

        def registracija(konstruktor: Konstruktor) -> Konstruktor:
            if ime in cls._registar:
                raise ValueError(f"Model '{ime}' je već registrovan")
            cls._registar[ime] = konstruktor
            return konstruktor

        return registracija

    @classmethod
    def napravi(cls, ime: str, **parametri: Any) -> Klasifikator:
        """Vraća novu instancu modela; `parametri` idu direktno u konstruktor modela."""
        try:
            konstruktor = cls._registar[ime]
        except KeyError:
            dostupni = ", ".join(cls.dostupni())
            raise ValueError(f"Nepoznat model '{ime}'. Dostupni: {dostupni}") from None
        return konstruktor(**parametri)

    @classmethod
    def dostupni(cls) -> list[str]:
        return sorted(cls._registar)

    @classmethod
    def odjavi(cls, ime: str) -> None:
        """Uklanja model iz registra (korisno u testovima)."""
        cls._registar.pop(ime, None)


@ModelFactory.registruj("linearni")
def _linearni(**parametri: Any) -> Klasifikator:
    parametri.setdefault("max_iter", 1000)
    return LogisticRegression(**parametri)  # type: ignore[no-any-return]


@ModelFactory.registruj("stablo")
def _stablo(**parametri: Any) -> Klasifikator:
    parametri.setdefault("random_state", 42)
    return DecisionTreeClassifier(**parametri)  # type: ignore[no-any-return]


@ModelFactory.registruj("knn")
def _knn(**parametri: Any) -> Klasifikator:
    return KNeighborsClassifier(**parametri)  # type: ignore[no-any-return]
