"""Konkretna implementacija protokola IzvorRezervacija."""
import csv
from pathlib import Path
from typing import Iterator

from rezervacije.modeli import SirovaRezervacija


class CsvIzvorRezervacija:
    def __init__(self, putanja: Path | str) -> None:
        self._putanja = Path(putanja)

    def ucitaj(self) -> Iterator[SirovaRezervacija]:
        with self._putanja.open(encoding="utf-8", newline="") as f:
            for red in csv.DictReader(f):
                yield SirovaRezervacija(**red)
