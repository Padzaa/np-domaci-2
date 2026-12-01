"""Korak 3: sporo vs NumPy vs Numba na istim podacima, uz provjeru istog rezultata."""

import csv
import timeit
from pathlib import Path

import matplotlib.pyplot as plt

from obrada.brzo import obradi_numba, obradi_numpy
from obrada.podaci import generisi
from obrada.sporo import obradi_sporo

REZULTATI = Path(__file__).resolve().parent.parent / "rezultati"
VELICINE = [10_000, 100_000, 500_000, 1_000_000]
VARIJANTE = {"sporo (Python)": obradi_sporo, "NumPy": obradi_numpy, "Numba": obradi_numba}

obradi_numba(generisi(100))  # JIT kompilacija van mjerenja

redovi = []
for n in VELICINE:
    df = generisi(n)
    referenca = obradi_sporo(df)
    vremena = {}
    for ime, f in VARIJANTE.items():
        assert f(df).isti_kao(referenca), f"{ime} daje drugačiji rezultat!"
        ponavljanja = 1 if (f is obradi_sporo and n >= 500_000) else 3
        vremena[ime] = min(timeit.repeat(lambda f=f: f(df), number=1, repeat=ponavljanja))
    red = {"redova": n, **{k: round(v, 4) for k, v in vremena.items()},
           "ubrzanje NumPy": round(vremena["sporo (Python)"] / vremena["NumPy"], 1),
           "ubrzanje Numba": round(vremena["sporo (Python)"] / vremena["Numba"], 1)}
    print(red)
    redovi.append(red)

with open(REZULTATI / "ubrzanje.csv", "w", newline="", encoding="utf-8") as f:
    pisac = csv.DictWriter(f, fieldnames=list(redovi[0]))
    pisac.writeheader()
    pisac.writerows(redovi)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
for ime in VARIJANTE:
    a1.plot(VELICINE, [r[ime] for r in redovi], marker="o", label=ime)
a1.set(xscale="log", yscale="log", xlabel="broj rezervacija", ylabel="vrijeme [s]",
       title="Vrijeme obrade (log-log)")
a1.legend()
a1.grid(alpha=0.3)
x = range(len(VELICINE))
a2.bar([i - 0.2 for i in x], [r["ubrzanje NumPy"] for r in redovi], 0.4, label="NumPy")
a2.bar([i + 0.2 for i in x], [r["ubrzanje Numba"] for r in redovi], 0.4, label="Numba")
a2.axhline(5, color="red", linestyle="--", label="cilj: 5×")
a2.set_xticks(list(x), [f"{n:,}" for n in VELICINE])
a2.set(xlabel="broj rezervacija", ylabel="ubrzanje [×]", title="Ubrzanje u odnosu na polaznu")
a2.set_ylim(0, max(r["ubrzanje Numba"] for r in redovi) * 1.3)
a2.legend(loc="upper left", ncol=3)
a2.grid(alpha=0.3, axis="y")
fig.tight_layout()
fig.savefig(REZULTATI / "ubrzanje.png", dpi=120)
