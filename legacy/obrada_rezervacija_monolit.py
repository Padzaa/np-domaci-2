"""
POLAZNI MONOLITNI SKRIPT (prije refaktoringa) - ostavljen samo radi poređenja.

Problemi:
- jedna funkcija radi sve: čita CSV, validira, računa cijene, štampa i upisuje izvještaj
- čvrsto vezan za fajl sistem i print -> ne može se testirati bez pravog fajla
- "magični" brojevi (cijene, popusti) razbacani po kodu
- nema tipova, rječnici umjesto modela
"""
import csv
from datetime import datetime


def obradi(putanja_csv, putanja_izvjestaja):
    rezervacije = []
    f = open(putanja_csv, encoding="utf-8")
    reader = csv.DictReader(f)
    for red in reader:
        rezervacije.append(red)
    f.close()

    validne = []
    greske = []
    for r in rezervacije:
        try:
            od = datetime.strptime(r["datum_od"], "%Y-%m-%d")
            do = datetime.strptime(r["datum_do"], "%Y-%m-%d")
        except Exception:
            greske.append(r["id"] + ": neispravan datum")
            continue
        if do <= od:
            greske.append(r["id"] + ": datum_do mora biti poslije datum_od")
            continue
        if int(r["broj_gostiju"]) <= 0:
            greske.append(r["id"] + ": broj gostiju mora biti pozitivan")
            continue
        if r["tip_sobe"] not in ("single", "double", "suite"):
            greske.append(r["id"] + ": nepoznat tip sobe")
            continue
        noci = (do - od).days
        if r["tip_sobe"] == "single":
            cijena = 40 * noci
        elif r["tip_sobe"] == "double":
            cijena = 65 * noci
        else:
            cijena = 120 * noci
        if noci >= 7:
            cijena = cijena * 0.9
        r["noci"] = noci
        r["cijena"] = round(cijena, 2)
        validne.append(r)

    ukupno = 0
    for v in validne:
        ukupno += v["cijena"]

    print("=== IZVJESTAJ O REZERVACIJAMA ===")
    for v in validne:
        print(v["id"], v["gost"], v["tip_sobe"], v["noci"], "noci", v["cijena"], "EUR")
    print("Ukupno:", round(ukupno, 2), "EUR")
    if greske:
        print("Greske:")
        for g in greske:
            print(" -", g)

    out = open(putanja_izvjestaja, "w", encoding="utf-8")
    out.write("Ukupno validnih: " + str(len(validne)) + "\n")
    out.write("Ukupan prihod: " + str(round(ukupno, 2)) + "\n")
    out.write("Broj gresaka: " + str(len(greske)) + "\n")
    out.close()


if __name__ == "__main__":
    obradi("data/rezervacije.csv", "izvjestaj.txt")
