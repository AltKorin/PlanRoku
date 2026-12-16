"""Zajęte terminy z Kalendarza przyjęć (kontrakt: Kalendarz/przyjecia/api.py; wzór klienta: Grafik/grafik/events.py).

Prawa (tests/test_kalendarz.py):
- brak konfiguracji albo firma spoza Konta = None (sekcji nie ma),
- Kalendarz nie działa, wolny albo zwraca śmieci = None, nigdy wyjątek: plan działa dalej,
- błąd pamiętany KALENDARZ_TTL_BLAD sekund, żeby martwy Kalendarz nie spowalniał każdego ekranu.
"""
import logging

import requests
from django.conf import settings
from django.core.cache import cache

log = logging.getLogger(__name__)
TOKEN = "konto-api-token"


def _token():
    if t := cache.get(TOKEN):
        return t
    r = requests.post(settings.OIDC_ISSUER + "/token/", data={"grant_type": "client_credentials", "scope": "api"},
                      auth=(settings.KONTO_API_CLIENT_ID, settings.KONTO_API_CLIENT_SECRET), timeout=settings.KALENDARZ_TIMEOUT)
    r.raise_for_status()
    d = r.json()
    cache.set(TOKEN, d["access_token"], max(1, int(d.get("expires_in", 3600)) - 60))
    return d["access_token"]


def _pobierz(firma, od, do):
    r = requests.get(settings.KALENDARZ_URL + "/api/przyjecia",
                     params={"firma": firma.firma, "od": od.isoformat(), "do": do.isoformat()},
                     headers={"Authorization": f"Bearer {_token()}"}, timeout=settings.KALENDARZ_TIMEOUT)
    if r.status_code == 404:
        return None
    if r.status_code == 401:
        cache.delete(TOKEN)
    r.raise_for_status()
    return [{"data": p["data"], "koniec": p.get("koniec") or p["data"], "start": p["start"], "rodzaj": p["rodzaj"],
             "goscie": p["goscie"], "wstepne": p["status"] == "wstepna"} for p in r.json()["przyjecia"]]


def zajete(firma, od, do):
    """[{data, koniec, start, rodzaj, goscie, wstepne}] albo None. Zakres najwyżej 62 dni (limit Kalendarza)."""
    if not (settings.KALENDARZ_URL and settings.KONTO_API_CLIENT_ID and settings.OIDC_ISSUER and firma.firma):
        return None
    klucz = f"zajete:{firma.pk}:{od}:{do}"
    w = cache.get(klucz)  # False = zapamiętany błąd
    if w is not None:
        return None if w is False else w
    try:
        w = _pobierz(firma, od, do)
    except (requests.RequestException, ValueError, KeyError, TypeError) as e:
        log.warning("Kalendarz przyjęć niedostępny dla firmy %s: %r", firma.pk, e)
        cache.set(klucz, False, settings.KALENDARZ_TTL_BLAD)
        return None
    cache.set(klucz, False if w is None else w, settings.KALENDARZ_TTL)
    return w
