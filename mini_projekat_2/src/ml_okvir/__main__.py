"""Demonstracija: tri modela na skupu iris. Pokretanje: python -m ml_okvir"""

from ml_okvir import (
    F1,
    IrisEksperiment,
    IstorijaPosmatrac,
    KonzolniLogger,
    ModelFactory,
    Odziv,
    Preciznost,
    Tacnost,
)


def main() -> None:
    metrike = [Tacnost(), Preciznost(), Odziv(), F1()]
    logger = KonzolniLogger()
    tabela: list[tuple[str, dict[str, float], float]] = []

    for ime in ModelFactory.dostupni():
        istorija = IstorijaPosmatrac()
        eksperiment = IrisEksperiment(ime, metrike)
        eksperiment.dodaj(logger)
        eksperiment.dodaj(istorija)
        rezultat = eksperiment.pokreni()
        trening = next(
            p["sekunde"]
            for d, p in istorija.dogadjaji
            if d == "vrijeme" and p["korak"] == "treniraj"
        )
        tabela.append((rezultat.model, rezultat.metrike, trening))
        print()

    zaglavlje = ["model", *(m.ime for m in metrike), "trening [ms]"]
    print(" | ".join(f"{z:>12}" for z in zaglavlje))
    for model, vrijednosti, sekunde in tabela:
        kolone = [model, *(f"{vrijednosti[m.ime]:.4f}" for m in metrike), f"{sekunde * 1000:.2f}"]
        print(" | ".join(f"{k:>12}" for k in kolone))


if __name__ == "__main__":
    main()
