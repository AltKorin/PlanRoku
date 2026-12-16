import secrets
from datetime import date

from django.contrib.auth.models import User

from plan.models import Akcja, Czlonek, Firma

HASLO = secrets.token_urlsafe(16)  # losowe, żeby skanery sekretów nie brały go za prawdziwe


def nowa_firma(nazwa="Karczma Testowa", **kw):
    return Firma.objects.create(nazwa=nazwa, **kw)


def nowa_akcja(firma, **kw):
    d = {"nazwa": "Kolacja", "od": date(2027, 5, 26), "termin_decyzji": date(2027, 4, 20), **kw}
    return Akcja.objects.create(firma=firma, **d)


def prowadzacy(firma, login="ola"):
    u = User.objects.create_user(login, f"{login}@example.com", HASLO, first_name=login.capitalize())
    Czlonek.objects.create(user=u, firma=firma)
    return u
