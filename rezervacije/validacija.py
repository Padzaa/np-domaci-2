"""Validacija - jedina odgovornost: od sirovog zapisa napraviti ispravnu Rezervaciju."""
from datetime import date, datetime

from rezervacije.modeli import Rezervacija, SirovaRezervacija, TipSobe


class NeispravnaRezervacija(ValueError):
    """Podiže se kada sirovi zapis ne prolazi validaciju."""


def _parsiraj_datum(vrijednost: str) -> date:
    try:
        return datetime.strptime(vrijednost, "%Y-%m-%d").date()
    except ValueError as e:
        raise NeispravnaRezervacija("neispravan datum") from e


def validiraj(sirova: SirovaRezervacija) -> Rezervacija:
    datum_od = _parsiraj_datum(sirova.datum_od)
    datum_do = _parsiraj_datum(sirova.datum_do)
    if datum_do <= datum_od:
        raise NeispravnaRezervacija("datum_do mora biti poslije datum_od")

    try:
        broj_gostiju = int(sirova.broj_gostiju)
    except ValueError as e:
        raise NeispravnaRezervacija("broj gostiju mora biti cijeli broj") from e
    if broj_gostiju <= 0:
        raise NeispravnaRezervacija("broj gostiju mora biti pozitivan")

    try:
        tip_sobe = TipSobe(sirova.tip_sobe)
    except ValueError as e:
        raise NeispravnaRezervacija("nepoznat tip sobe") from e

    return Rezervacija(sirova.id, sirova.gost, tip_sobe, datum_od, datum_do, broj_gostiju)
