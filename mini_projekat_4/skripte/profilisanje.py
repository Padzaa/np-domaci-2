"""Korak 2: pronalaženje uskog grla u polaznoj funkciji (cProfile + timeit)."""

import cProfile
import io
import pstats
import timeit
from pathlib import Path

from obrada.podaci import generisi
from obrada.sporo import obradi_sporo

REZULTATI = Path(__file__).resolve().parent.parent / "rezultati"

df = generisi(200_000)

vrijeme = min(timeit.repeat(lambda: obradi_sporo(df), number=1, repeat=3))

profiler = cProfile.Profile()
profiler.runcall(obradi_sporo, df)
izlaz = io.StringIO()
pstats.Stats(profiler, stream=izlaz).sort_stats("tottime").print_stats(12)
tekst = f"timeit obradi_sporo (200k redova, najbolje od 3): {vrijeme:.3f} s\n\n{izlaz.getvalue()}"
REZULTATI.mkdir(exist_ok=True)
(REZULTATI / "profil_sporo.txt").write_text(tekst, encoding="utf-8")
print(tekst)
