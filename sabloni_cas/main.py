from pathlib import Path

from dodaci import BoravisnaTaksa, Popust
from tarife import ucitaj_tarifu

tarifa = ucitaj_tarifu(Path(__file__).parent / "config" / "tarifa.json")
noci = 3

print(f"Osnovna tarifa:            {tarifa.cijena(noci):.2f} EUR")
print(f"Sa popustom 10 %:          {Popust(tarifa, 10).cijena(noci):.2f} EUR")
print(f"Sa taksom 1.50/noć:        {BoravisnaTaksa(tarifa, 1.5).cijena(noci):.2f} EUR")
print(f"Popust pa taksa:           {BoravisnaTaksa(Popust(tarifa, 10), 1.5).cijena(noci):.2f} EUR")
