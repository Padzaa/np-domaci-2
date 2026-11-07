"""Orkestracija obrade. Zavisi isključivo od apstrakcija (Protocol), ne od konkretnih klasa."""
from rezervacije.cjenovnik import izracunaj_cijenu
from rezervacije.modeli import GreskaValidacije, ObracunataRezervacija, RezultatObrade
from rezervacije.protokoli import IzvorRezervacija, Izvjestavac
from rezervacije.validacija import NeispravnaRezervacija, validiraj


class ObradaRezervacija:
    def __init__(self, izvor: IzvorRezervacija, izvjestavac: Izvjestavac) -> None:
        self._izvor = izvor
        self._izvjestavac = izvjestavac

    def obradi(self) -> RezultatObrade:
        rezultat = RezultatObrade()
        for sirova in self._izvor.ucitaj():
            try:
                rezervacija = validiraj(sirova)
            except NeispravnaRezervacija as e:
                rezultat.greske.append(GreskaValidacije(sirova.id, str(e)))
                continue
            rezultat.obracunate.append(ObracunataRezervacija(rezervacija, izracunaj_cijenu(rezervacija)))

        self._izvjestavac.izvjesti(rezultat)
        return rezultat
