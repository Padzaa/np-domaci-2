"""Korak 4: skaliranje na veći skup (20 miliona rezervacija, 40 CSV fajlova) pomoću Dask-a."""

import csv
import time
from functools import reduce
from operator import add
from pathlib import Path

import dask
import matplotlib.pyplot as plt
from dask.distributed import Client, LocalCluster

from obrada.podaci import snimi_particije
from obrada.skaliranje import obradi_dask, obradi_fajl

KOREN = Path(__file__).resolve().parent.parent
REZULTATI = KOREN / "rezultati"
UKUPNO, PO_FAJLU = 20_000_000, 500_000
RADNICI = [1, 2, 4, 8]


def bez_daska(fajlovi):
    """Referenca: isti NumPy kod, fajl po fajl, u jednom procesu."""
    return reduce(add, (obradi_fajl(f) for f in fajlovi))


def izmjeri(f, *args):
    t = time.perf_counter()
    rezultat = f(*args)
    return time.perf_counter() - t, rezultat


if __name__ == "__main__":
    print("Generisanje podataka (samo prvi put)...")
    fajlovi = snimi_particije(KOREN / "podaci_veliki", UKUPNO, PO_FAJLU)
    velicina_mb = sum(f.stat().st_size for f in fajlovi) / 1e6

    t_ref, referenca = izmjeri(bez_daska, fajlovi)
    print(f"bez Dask-a (1 proces): {t_ref:.2f} s | {referenca.sazetak()}")

    redovi = [{"konfiguracija": "bez Dask-a (1 proces)", "radnika": 1,
               "vrijeme_s": round(t_ref, 2), "ubrzanje": 1.0}]
    for n in RADNICI:
        with LocalCluster(n_workers=n, threads_per_worker=1, memory_limit="3GiB",
                          dashboard_address=None) as klaster, Client(klaster):
            t, rezultat = izmjeri(obradi_dask, fajlovi)
        assert rezultat.isti_kao(referenca), "Dask daje drugačiji rezultat!"
        print(f"Dask {n} radnika: {t:.2f} s (ubrzanje {t_ref / t:.2f}×)")
        redovi.append({"konfiguracija": f"Dask, {n} radnika", "radnika": n,
                       "vrijeme_s": round(t, 2), "ubrzanje": round(t_ref / t, 2)})

    with dask.config.set(scheduler="threads", num_workers=8):
        t, rezultat = izmjeri(obradi_dask, fajlovi)
    assert rezultat.isti_kao(referenca)
    print(f"Dask threads (8 niti): {t:.2f} s (ubrzanje {t_ref / t:.2f}×)")
    redovi.append({"konfiguracija": "Dask, 8 niti (threads)", "radnika": 8,
                   "vrijeme_s": round(t, 2), "ubrzanje": round(t_ref / t, 2)})

    with open(REZULTATI / "dask.csv", "w", newline="", encoding="utf-8") as f:
        pisac = csv.DictWriter(f, fieldnames=list(redovi[0]))
        pisac.writeheader()
        pisac.writerows(redovi)

    procesi = [r for r in redovi if r["konfiguracija"].startswith("Dask,") and "niti" not in
               r["konfiguracija"]]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 4.5))
    a1.bar([r["konfiguracija"].replace(", ", "\n").replace(" (", "\n(") for r in redovi],
           [r["vrijeme_s"] for r in redovi], color=["gray"] + ["tab:blue"] * 4 + ["tab:orange"])
    a1.tick_params(axis="x", labelsize=8)
    a1.set(ylabel="vrijeme [s]",
           title=f"{UKUPNO / 1e6:.0f} mil. rezervacija ({velicina_mb:,.0f} MB CSV)")
    a1.grid(alpha=0.3, axis="y")
    a2.plot(RADNICI, [r["ubrzanje"] for r in procesi], marker="o", label="izmjereno")
    a2.plot(RADNICI, RADNICI, linestyle="--", color="gray", label="idealno (linearno)")
    a2.set(xlabel="broj Dask radnika (procesa)", ylabel="ubrzanje [×]",
           title="Ubrzanje u odnosu na obradu bez Dask-a", xticks=RADNICI)
    a2.legend()
    a2.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig(REZULTATI / "dask.png", dpi=120)
