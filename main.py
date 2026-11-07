"""Ulazna tačka (composition root): jedino mjesto gdje se biraju konkretne implementacije."""
from rezervacije.izvjestavanje import KonzolniIzvjestavac
from rezervacije.izvori import CsvIzvorRezervacija
from rezervacije.servis import ObradaRezervacija

if __name__ == "__main__":
    obrada = ObradaRezervacija(
        izvor=CsvIzvorRezervacija("data/rezervacije.csv"),
        izvjestavac=KonzolniIzvjestavac(),
        # za izvještaj u fajl: izvjestavac=FajlIzvjestavac("izvjestaj.txt")
    )
    obrada.obradi()
