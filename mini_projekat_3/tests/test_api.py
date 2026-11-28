import logging
from typing import Any

import pytest
from fastapi.testclient import TestClient


def polja_gresaka(odgovor: Any) -> list[str]:
    return [g["polje"] for g in odgovor.json()["greske"]]


# --- /health ---------------------------------------------------------------------------------


def test_health(klijent: TestClient) -> None:
    r = klijent.get("/health")

    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


# --- /cijena ---------------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("zahtjev", "ocekivano"),
    [
        ({"noci": 3, "cijena_noci": 80}, 240.0),
        ({"noci": 2, "cijena_noci": 50.0, "popust": 0.5}, 50.0),
        ({"noci": 3, "cijena_noci": 80.1, "popust": 0.1}, 216.27),  # zaokruženo na 2 decimale
        ({"noci": 1, "cijena_noci": 100, "popust": 1.0}, 0.0),  # granica: 100 % popusta
        ({"noci": 30, "cijena_noci": 10_000}, 300_000.0),  # granice: maks. noći i cijena
    ],
)
def test_cijena_ispravan_zahtjev(
    klijent: TestClient, zahtjev: dict[str, Any], ocekivano: float
) -> None:
    r = klijent.post("/cijena", json=zahtjev)

    assert r.status_code == 200
    assert r.json() == {"iznos": ocekivano}


@pytest.mark.parametrize(
    ("zahtjev", "polje"),
    [
        ({"noci": 0, "cijena_noci": 80}, "noci"),  # ispod donje granice
        ({"noci": 31, "cijena_noci": 80}, "noci"),  # iznad gornje granice
        ({"noci": 3, "cijena_noci": 0}, "cijena_noci"),
        ({"noci": 3, "cijena_noci": -5}, "cijena_noci"),
        ({"noci": 3, "cijena_noci": 80, "popust": 1.01}, "popust"),
        ({"noci": "3", "cijena_noci": 80}, "noci"),  # string se ne konvertuje tiho
        ({"noci": True, "cijena_noci": 80}, "noci"),
        ({"cijena_noci": 80}, "noci"),  # obavezno polje nedostaje
        ({"noci": 3, "cijena_noci": 80, "admin": True}, "admin"),  # nepoznato polje
    ],
)
def test_cijena_neispravan_unos(klijent: TestClient, zahtjev: dict[str, Any], polje: str) -> None:
    r = klijent.post("/cijena", json=zahtjev)

    assert r.status_code == 422
    assert r.json()["detail"] == "Neispravan unos"
    assert polje in polja_gresaka(r)


@pytest.mark.parametrize(
    "sadrzaj", ['{"noci": 3, "cijena_noci": NaN}', '{"noci": 3, "cijena_noci": Infinity}']
)
def test_cijena_odbija_nan_i_beskonacno(klijent: TestClient, sadrzaj: str) -> None:
    r = klijent.post("/cijena", content=sadrzaj, headers={"Content-Type": "application/json"})

    assert r.status_code == 422


def test_neispravan_json_vraca_422(klijent: TestClient) -> None:
    r = klijent.post("/cijena", content="{noci: 3", headers={"Content-Type": "application/json"})

    assert r.status_code == 422
    assert r.json()["detail"] == "Neispravan unos"


# --- /sobe -----------------------------------------------------------------------------------


def test_lista_soba(klijent: TestClient) -> None:
    r = klijent.get("/sobe")

    assert r.status_code == 200
    assert r.json() == [
        {"tip": "single", "cijena_po_noci": 40.0, "kapacitet": 1},
        {"tip": "double", "cijena_po_noci": 65.0, "kapacitet": 2},
        {"tip": "suite", "cijena_po_noci": 120.0, "kapacitet": 4},
    ]


# --- /rezervacije/obracun --------------------------------------------------------------------


def test_obracun_rezervacije(klijent: TestClient, rezervacija: dict[str, Any]) -> None:
    r = klijent.post("/rezervacije/obracun", json=rezervacija)

    assert r.status_code == 200
    assert r.json() == {
        "gost": "Ana Anić",
        "tip_sobe": "double",
        "broj_noci": 4,
        "cijena_po_noci": 65.0,
        "popust": 0.0,
        "iznos": 260.0,
    }


@pytest.mark.parametrize(
    ("datum_do", "noci", "popust", "ocekivano"),
    [
        ("2026-07-02", 1, 0.0, 120.0),  # najkraći boravak
        ("2026-07-07", 6, 0.0, 720.0),  # dan prije praga za popust
        ("2026-07-08", 7, 0.1, 756.0),  # prag: 7 noći -> 10 % popusta
        ("2026-07-31", 30, 0.1, 3240.0),  # najduži dozvoljeni boravak
    ],
)
def test_obracun_granice_boravka_i_popusta(
    klijent: TestClient,
    rezervacija: dict[str, Any],
    datum_do: str,
    noci: int,
    popust: float,
    ocekivano: float,
) -> None:
    rezervacija |= {"tip_sobe": "suite", "datum_do": datum_do}

    tijelo = klijent.post("/rezervacije/obracun", json=rezervacija).json()

    assert (tijelo["broj_noci"], tijelo["popust"], tijelo["iznos"]) == (noci, popust, ocekivano)


def test_obracun_uklanja_razmake_oko_imena(
    klijent: TestClient, rezervacija: dict[str, Any]
) -> None:
    rezervacija["gost"] = "  Ana Anić  "

    assert klijent.post("/rezervacije/obracun", json=rezervacija).json()["gost"] == "Ana Anić"


@pytest.mark.parametrize(
    ("izmjena", "polje", "poruka"),
    [
        ({"datum_do": "2026-07-01"}, "body", "datum_do mora biti poslije datum_od"),
        ({"datum_do": "2026-06-30"}, "body", "datum_do mora biti poslije datum_od"),
        ({"datum_do": "2026-08-01"}, "body", "boravak može trajati najviše 30 noći"),
        ({"broj_gostiju": 3}, "body", "soba tipa double prima najviše 2 gostiju"),
        ({"broj_gostiju": 0}, "broj_gostiju", None),
        ({"tip_sobe": "penthouse"}, "tip_sobe", None),
        ({"datum_od": "2026-02-30"}, "datum_od", None),  # nepostojeći datum
        ({"datum_od": "01.07.2026"}, "datum_od", None),  # pogrešan format
        ({"gost": "   "}, "gost", None),  # samo razmaci
        ({"gost": "A" * 101}, "gost", None),  # predugačko ime
        ({"gost": "Ana\nlažni log zapis"}, "gost", None),  # kontrolni znakovi
    ],
)
def test_obracun_neispravan_unos(
    klijent: TestClient,
    rezervacija: dict[str, Any],
    izmjena: dict[str, Any],
    polje: str,
    poruka: str | None,
) -> None:
    rezervacija |= izmjena

    r = klijent.post("/rezervacije/obracun", json=rezervacija)

    assert r.status_code == 422
    greske = r.json()["greske"]
    assert polje in [g["polje"] for g in greske]
    if poruka is not None:
        assert poruka in [g["poruka"] for g in greske]


def test_odgovor_na_gresku_ne_vraca_korisnicki_unos(
    klijent: TestClient, rezervacija: dict[str, Any]
) -> None:
    rezervacija["gost"] = "<script>alert(1)</script>" + "x" * 100

    r = klijent.post("/rezervacije/obracun", json=rezervacija)

    assert r.status_code == 422
    assert "<script>" not in r.text
    assert all(set(g) == {"polje", "poruka"} for g in r.json()["greske"])


def test_log_ne_sadrzi_ime_gosta(
    klijent: TestClient, rezervacija: dict[str, Any], caplog: pytest.LogCaptureFixture
) -> None:
    with caplog.at_level(logging.INFO, logger="rezervacije_api"):
        klijent.post("/rezervacije/obracun", json=rezervacija)

    assert "obracun rezervacije: tip=double noci=4" in caplog.text
    assert "Ana" not in caplog.text


def test_nepoznata_ruta_vraca_404(klijent: TestClient) -> None:
    assert klijent.get("/nepostojeca").status_code == 404
