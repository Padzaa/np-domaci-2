"""Konkretne implementacije protokola Izvjestavac."""
from pathlib import Path
from typing import Callable

from rezervacije.modeli import RezultatObrade


class KonzolniIzvjestavac:
    def __init__(self, ispis: Callable[[str], None] = print) -> None:
        self._ispis = ispis

    def izvjesti(self, rezultat: RezultatObrade) -> None:
        self._ispis("=== IZVJEŠTAJ O REZERVACIJAMA ===")
        for o in rezultat.obracunate:
            r = o.rezervacija
            self._ispis(f"{r.id} {r.gost} {r.tip_sobe.value} {r.broj_noci} noći {o.cijena:.2f} EUR")
        self._ispis(f"Ukupno: {rezultat.ukupan_prihod:.2f} EUR")
        for g in rezultat.greske:
            self._ispis(f"Greška - {g.id_rezervacije}: {g.poruka}")


class FajlIzvjestavac:
    def __init__(self, putanja: Path | str) -> None:
        self._putanja = Path(putanja)

    def izvjesti(self, rezultat: RezultatObrade) -> None:
        self._putanja.write_text(
            f"Ukupno validnih: {len(rezultat.obracunate)}\n"
            f"Ukupan prihod: {rezultat.ukupan_prihod:.2f}\n"
            f"Broj grešaka: {len(rezultat.greske)}\n",
            encoding="utf-8",
        )
