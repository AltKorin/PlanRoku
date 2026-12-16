from datetime import date

import pytest
import requests
from django.core.cache import cache

from plan import kalendarz

OD, DO = date(2027, 2, 1), date(2027, 2, 28)
P = {"id": 1, "data": "2027-02-06", "koniec": "2027-02-06", "start": "14:00", "rodzaj": "wesele", "goscie": 80, "status": "wstepna"}


class Odp:
    def __init__(self, status=200, dane=None):
        self.status_code, self.dane = status, dane

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(self.status_code)

    def json(self):
        if self.dane is None:
            raise ValueError("śmieci")
        return self.dane


@pytest.fixture
def konto(settings, firma, monkeypatch):
    cache.clear()
    settings.KALENDARZ_URL, settings.OIDC_ISSUER, settings.KONTO_API_CLIENT_ID = "https://k.example", "https://o.example", "id"
    firma.firma = "uuid"
    firma.save()
    monkeypatch.setattr(requests, "post", lambda *a, **kw: Odp(dane={"access_token": "t", "expires_in": 3600}))
    yield firma
    cache.clear()


def test_bez_konfiguracji_sekcji_nie_ma(firma):
    assert kalendarz.zajete(firma, OD, DO) is None


def test_zajete_bez_danych_klienta(konto, monkeypatch):
    monkeypatch.setattr(requests, "get", lambda *a, **kw: Odp(dane={"przyjecia": [{**P, "klient": "Kowalscy"}]}))
    w = kalendarz.zajete(konto, OD, DO)
    assert w[0]["rodzaj"] == "wesele" and w[0]["wstepne"] is True and "klient" not in w[0]


@pytest.mark.parametrize("odp", [Odp(500), Odp(404), Odp(401), Odp(200, None), Odp(200, {}), Odp(200, []), requests.Timeout()])
def test_awaria_to_brak_sekcji_i_jedno_pytanie(konto, monkeypatch, odp):
    ile = []

    def get(*a, **kw):
        ile.append(1)
        if isinstance(odp, Exception):
            raise odp
        return odp
    monkeypatch.setattr(requests, "get", get)
    assert kalendarz.zajete(konto, OD, DO) is None and kalendarz.zajete(konto, OD, DO) is None
    assert len(ile) == 1
