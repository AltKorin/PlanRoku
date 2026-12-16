import json

import pytest

from tests_pomoc import nowa_firma, prowadzacy


@pytest.fixture(autouse=True)
def bez_vite(settings):
    settings.DJANGO_VITE = {"default": {**settings.DJANGO_VITE["default"], "dev_mode": True}}


@pytest.fixture
def firma(db):
    return nowa_firma()


@pytest.fixture
def user(firma):
    return prowadzacy(firma)


@pytest.fixture
def panel(client, user):
    """Klient zalogowany; .dane(url) = props strony Inertia, .wyslij(url, dict) = POST jak z przeglądarki."""
    client.force_login(user)
    return Panel(client)


class Panel:
    def __init__(self, client):
        self.c = client

    def dane(self, url):
        r = self.c.get(url, headers={"X-Inertia": "true", "X-Inertia-Version": "1.0"})
        assert r.status_code == 200, (url, r.status_code)
        return r.json()["props"]

    def wyslij(self, url, d=None):
        return self.c.post(url, json.dumps(d or {}), content_type="application/json",
                           headers={"X-Inertia": "true", "X-Inertia-Version": "1.0"})
