from typing import Any

import pytest
from fastapi.testclient import TestClient

from rezervacije_api.main import app


@pytest.fixture
def klijent() -> TestClient:
    return TestClient(app)


@pytest.fixture
def rezervacija() -> dict[str, Any]:
    """Ispravan zahtjev za obračun; testovi mijenjaju samo polje koje provjeravaju."""
    return {
        "gost": "Ana Anić",
        "tip_sobe": "double",
        "datum_od": "2026-07-01",
        "datum_do": "2026-07-05",
        "broj_gostiju": 2,
    }
