"""Decorator šablon: mjerenje vremena izvršavanja bez izmjene same funkcije."""

import functools
import logging
import time
from collections.abc import Callable

from ml_okvir.posmatraci import Subjekt

log = logging.getLogger(__name__)


def mjeri_vrijeme[**P, R](funkcija: Callable[P, R]) -> Callable[P, R]:
    """Mjeri trajanje poziva.

    Ako je funkcija metoda objekta koji je `Subjekt` (npr. eksperiment), trajanje se šalje
    posmatračima kao događaj `vrijeme`; u suprotnom se samo loguje.
    """

    @functools.wraps(funkcija)
    def omotac(*args: P.args, **kwargs: P.kwargs) -> R:
        pocetak = time.perf_counter()
        try:
            return funkcija(*args, **kwargs)
        finally:
            sekunde = time.perf_counter() - pocetak
            if args and isinstance(args[0], Subjekt):
                args[0].obavijesti("vrijeme", korak=funkcija.__name__, sekunde=sekunde)
            else:
                log.info("%s je trajala %.6f s", funkcija.__name__, sekunde)

    return omotac
