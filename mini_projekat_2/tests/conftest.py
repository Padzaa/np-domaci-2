import pytest

from ml_okvir import F1, IstorijaPosmatrac, Metrika, Odziv, Preciznost, Tacnost


@pytest.fixture
def metrike() -> list[Metrika]:
    return [Tacnost(), Preciznost(), Odziv(), F1()]


@pytest.fixture
def istorija() -> IstorijaPosmatrac:
    return IstorijaPosmatrac()
