"""FastAPI servis za obračun cijene hotelskih rezervacija.

Pokretanje: uvicorn rezervacije_api.main:app --app-dir src
"""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from rezervacije_api.cjenovnik import CIJENE_PO_NOCI, KAPACITET, iznos, popust_za_boravak
from rezervacije_api.modeli import (
    ObracunRezervacije,
    OdgovorCijene,
    Soba,
    ZahtjevCijene,
    ZahtjevRezervacije,
)

logger = logging.getLogger(__name__)

app = FastAPI(title="Rezervacije API", version="0.3.0")


@app.exception_handler(RequestValidationError)
async def neispravan_unos(_: Request, exc: RequestValidationError) -> JSONResponse:
    # Vraća samo polje i poruku - korisnički unos se ne vraća nazad (ni ne loguje).
    greske = [
        {"polje": ".".join(str(dio) for dio in g["loc"][1:]) or "body", "poruka": g["msg"]}
        for g in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": "Neispravan unos", "greske": greske})


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/cijena", response_model=OdgovorCijene)
def izracunaj_cijenu(z: ZahtjevCijene) -> OdgovorCijene:
    return OdgovorCijene(iznos=iznos(z.noci, z.cijena_noci, z.popust))


@app.get("/sobe", response_model=list[Soba])
def lista_soba() -> list[Soba]:
    return [
        Soba(tip=tip, cijena_po_noci=cijena, kapacitet=KAPACITET[tip])
        for tip, cijena in CIJENE_PO_NOCI.items()
    ]


@app.post("/rezervacije/obracun", response_model=ObracunRezervacije)
def obracunaj_rezervaciju(z: ZahtjevRezervacije) -> ObracunRezervacije:
    cijena_noci = CIJENE_PO_NOCI[z.tip_sobe]
    popust = popust_za_boravak(z.broj_noci)
    # Loguju se samo neosjetljiva polja - ime gosta je lični podatak.
    logger.info("obracun rezervacije: tip=%s noci=%d", z.tip_sobe.value, z.broj_noci)
    return ObracunRezervacije(
        gost=z.gost,
        tip_sobe=z.tip_sobe,
        broj_noci=z.broj_noci,
        cijena_po_noci=cijena_noci,
        popust=popust,
        iznos=iznos(z.broj_noci, cijena_noci, popust),
    )
