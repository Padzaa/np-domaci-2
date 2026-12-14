"""Observer šablon: eksperiment obavještava prijavljene posmatrače o toku treninga."""

from dataclasses import dataclass, field
from typing import Any, Protocol


class Posmatrac(Protocol):
    def azuriraj(self, dogadjaj: str, podaci: dict[str, Any]) -> None: ...


class Subjekt:
    """Čuva listu posmatrača i šalje im događaje."""

    def __init__(self) -> None:
        self._posmatraci: list[Posmatrac] = []

    # Posmatrači se porede po identitetu (`is`), ne po `==`: dva različita posmatrača mogu
    # biti "jednaka" (npr. dvije prazne istorije), a oba treba da dobijaju događaje.
    def dodaj(self, posmatrac: Posmatrac) -> None:
        if not any(p is posmatrac for p in self._posmatraci):
            self._posmatraci.append(posmatrac)

    def ukloni(self, posmatrac: Posmatrac) -> None:
        self._posmatraci = [p for p in self._posmatraci if p is not posmatrac]

    def obavijesti(self, dogadjaj: str, **podaci: Any) -> None:
        for posmatrac in self._posmatraci:
            posmatrac.azuriraj(dogadjaj, podaci)


class KonzolniLogger:
    """Ispisuje svaki događaj u konzolu."""

    def azuriraj(self, dogadjaj: str, podaci: dict[str, Any]) -> None:
        opis = ", ".join(f"{k}={_formatiraj(v)}" for k, v in podaci.items())
        print(f"[{dogadjaj}] {opis}")


@dataclass
class IstorijaPosmatrac:
    """Pamti sve događaje, npr. za kasniju analizu ili testove."""

    dogadjaji: list[tuple[str, dict[str, Any]]] = field(default_factory=list)

    def azuriraj(self, dogadjaj: str, podaci: dict[str, Any]) -> None:
        self.dogadjaji.append((dogadjaj, dict(podaci)))

    def imena(self) -> list[str]:
        return [ime for ime, _ in self.dogadjaji]


def _formatiraj(vrijednost: Any) -> str:
    return f"{vrijednost:.4f}" if isinstance(vrijednost, float) else str(vrijednost)
