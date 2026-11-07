"""Scenarij C - Strategy: način obračuna se bira u toku rada. Strategije su obične funkcije."""
from typing import Callable

Obracun = Callable[[float], float]


def standardna(osnovica: float) -> float:
    return osnovica


def studentska(osnovica: float) -> float:
    return round(osnovica * 0.8, 2)


def akcijska(osnovica: float) -> float:
    return round(osnovica * 0.7, 2)


def vip(osnovica: float) -> float:
    return round(osnovica * 0.85, 2)


OBRACUNI: dict[str, Obracun] = {
    "standardna": standardna,
    "studentska": studentska,
    "akcijska": akcijska,
    "vip": vip,
}


class NepoznatObracun(ValueError):
    pass


def izaberi_obracun(naziv: str) -> Obracun:
    try:
        return OBRACUNI[naziv]
    except KeyError:
        raise NepoznatObracun(
            f"Nepoznat obračun '{naziv}'. Dozvoljeni: {', '.join(OBRACUNI)}"
        ) from None
