"""Pydantic modeli ulaza i izlaza API-ja."""
from datetime import date
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator
from pydantic_core import PydanticCustomError

from rezervacije_api.cjenovnik import KAPACITET, MAKS_NOCI, TipSobe

# extra="forbid": nepoznata polja se odbijaju; allow_inf_nan=False: NaN i Infinity nijesu brojevi.
# Numerička polja imaju strict=True - bez tihe konverzije ("3" -> 3, true -> 1).
STROGI_ULAZ = ConfigDict(extra="forbid", allow_inf_nan=False)

ImeGosta = Annotated[
    str,
    StringConstraints(strip_whitespace=True, min_length=1, max_length=100,
                      pattern=r"^[^\x00-\x1f\x7f]+$"),
]


class ZahtjevCijene(BaseModel):
    model_config = STROGI_ULAZ

    noci: int = Field(strict=True, ge=1, le=MAKS_NOCI)
    cijena_noci: float = Field(strict=True, gt=0, le=10_000)
    popust: float = Field(default=0.0, strict=True, ge=0.0, le=1.0)


class OdgovorCijene(BaseModel):
    iznos: float


class Soba(BaseModel):
    tip: TipSobe
    cijena_po_noci: float
    kapacitet: int


class ZahtjevRezervacije(BaseModel):
    model_config = STROGI_ULAZ

    gost: ImeGosta
    tip_sobe: TipSobe
    datum_od: date
    datum_do: date
    broj_gostiju: int = Field(strict=True, ge=1)

    @model_validator(mode="after")
    def provjeri_boravak(self) -> Self:
        if self.datum_do <= self.datum_od:
            raise PydanticCustomError("datumi", "datum_do mora biti poslije datum_od")
        if self.broj_noci > MAKS_NOCI:
            raise PydanticCustomError(
                "predug_boravak", "boravak može trajati najviše {maks} noći", {"maks": MAKS_NOCI}
            )
        kapacitet = KAPACITET[self.tip_sobe]
        if self.broj_gostiju > kapacitet:
            raise PydanticCustomError(
                "kapacitet",
                "soba tipa {tip} prima najviše {kapacitet} gostiju",
                {"tip": self.tip_sobe.value, "kapacitet": kapacitet},
            )
        return self

    @property
    def broj_noci(self) -> int:
        return (self.datum_do - self.datum_od).days


class ObracunRezervacije(BaseModel):
    gost: str
    tip_sobe: TipSobe
    broj_noci: int
    cijena_po_noci: float
    popust: float
    iznos: float
