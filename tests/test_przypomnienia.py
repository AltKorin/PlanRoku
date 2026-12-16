from datetime import timedelta
from io import StringIO

import pytest
from django.core import mail
from django.core.management import CommandError, call_command
from django.utils import timezone

from plan.models import Przypomnienie
from tests_pomoc import nowa_akcja, nowa_firma, prowadzacy


@pytest.fixture(autouse=True)
def poczta(settings):
    settings.POCZTA_GOTOWA = True


def wyslij(**kw):
    out = StringIO()
    call_command("wyslij_przypomnienia", stdout=out, stderr=out, **kw)
    return out.getvalue()


def test_nic_nie_czeka_nic_nie_wychodzi(user):
    wyslij()
    assert not mail.outbox


def test_mail_raz_w_tygodniu_tylko_o_swojej_firmie(firma, user):
    dzis = timezone.localdate()
    nowa_akcja(firma, nazwa="Andrzejki", od=dzis + timedelta(days=30), termin_decyzji=dzis)
    inna = nowa_firma("Inna")
    prowadzacy(inna, "jan")
    wyslij(podglad=True)
    assert not mail.outbox
    wyslij(); wyslij()
    assert len(mail.outbox) == 1
    m = mail.outbox[0]
    assert m.to == ["ola@example.com"] and "Andrzejki" in m.body and "no-reply@sudomie.pl" in m.from_email


def test_wylaczone_i_bez_adresu(firma, user):
    nowa_akcja(firma, od=timezone.localdate() + timedelta(days=3), termin_decyzji=timezone.localdate())
    firma.czlonkowie.update(przypomnienia=False)
    wyslij()
    assert not mail.outbox


def test_awaria_poczty_nie_udaje_wysylki(firma, user, monkeypatch):
    nowa_akcja(firma, od=timezone.localdate() + timedelta(days=3), termin_decyzji=timezone.localdate())

    def pada(*a, **kw):
        raise ConnectionError("serwer poczty")
    monkeypatch.setattr("plan.management.commands.wyslij_przypomnienia.send_mail", pada)
    with pytest.raises(CommandError):
        wyslij()
    assert not Przypomnienie.objects.exists()


def test_produkcja_bez_hasla_odmawia(db, settings):
    settings.POCZTA_GOTOWA = False
    with pytest.raises(CommandError):
        wyslij()
