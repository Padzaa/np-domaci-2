"""Strategy šablon: metrike su zamjenjive strategije sa istim interfejsom."""

from abc import ABC, abstractmethod
from typing import Any

from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score


class Metrika(ABC):
    """Strategija za ocjenu predikcija. Kod iris-a (3 klase) koristi se makro prosjek."""

    ime: str

    @abstractmethod
    def izracunaj(self, y_stvarno: Any, y_predvidjeno: Any) -> float: ...


class Tacnost(Metrika):
    ime = "tacnost"

    def izracunaj(self, y_stvarno: Any, y_predvidjeno: Any) -> float:
        return float(accuracy_score(y_stvarno, y_predvidjeno))


class Preciznost(Metrika):
    ime = "preciznost"

    def izracunaj(self, y_stvarno: Any, y_predvidjeno: Any) -> float:
        return float(precision_score(y_stvarno, y_predvidjeno, average="macro", zero_division=0))


class Odziv(Metrika):
    ime = "odziv"

    def izracunaj(self, y_stvarno: Any, y_predvidjeno: Any) -> float:
        return float(recall_score(y_stvarno, y_predvidjeno, average="macro", zero_division=0))


class F1(Metrika):
    ime = "f1"

    def izracunaj(self, y_stvarno: Any, y_predvidjeno: Any) -> float:
        return float(f1_score(y_stvarno, y_predvidjeno, average="macro", zero_division=0))
