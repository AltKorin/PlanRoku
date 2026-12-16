"""Bramki widoków: dostęp, obce dane, złe wejście, komplet dodaj/zmień/usuń."""
from datetime import timedelta

import pytest
from django.urls import get_resolver
from django.utils import timezone

from core_audit.models import LoginEvent
from plan import uslugi
from plan.models import OPUBLIKOWANA, ROBIMY, Akcja, LinkDecyzji, Okazja, Publikacja
from tests_pomoc import nowa_akcja, nowa_firma, prowadzacy

AKCJA = {"nazwa": "Kolacja dla dwojga", "od": "2027-02-14", "cena": "199 zł", "miejsca": 20}
BEZ_LOGOWANIA = {"zdrowie/", "robots.txt", "logowanie/", "wyloguj/", "d/<str:token>/"}


def test_kazdy_ekran_wymaga_logowania(client, firma):
    for wzor in get_resolver().url_patterns:
        sciezka = str(wzor.pattern)
        if sciezka in BEZ_LOGOWANIA or sciezka in ("serwis/", "oidc/"):
            continue
        r = client.post("/" + sciezka.replace("<int:pk>", "1"), "{}", content_type="application/json")
        assert r.status_code == 302 and r.url.startswith("/logowanie/"), sciezka


def test_obce_dane_to_404(panel):
    obca = nowa_firma("Inna")
    a, o = nowa_akcja(obca), obca.okazje.create(nazwa="x", od="2027-01-01")
    p, l = obca.publikacje.create(data="2027-01-01", temat="x", status=OPUBLIKOWANA), obca.linki.create(osoba="x")
    for url in (f"/akcje/{a.pk}/", f"/akcje/{a.pk}/edycja/", f"/okazje/{o.pk}/", f"/publikacje/{p.pk}/"):
        assert panel.c.get(url).status_code == 404, url
    for url in (f"/akcje/{a.pk}/usun/", f"/akcje/{a.pk}/decyzja/", f"/akcje/{a.pk}/rozpisz/", f"/okazje/{o.pk}/usun/",
                f"/publikacje/{p.pk}/usun/", f"/publikacje/{p.pk}/wyniki/", f"/publikacje/{p.pk}/opublikowana/",
                f"/linki/{l.pk}/", f"/linki/{l.pk}/usun/", f"/firma/{obca.pk}/"):
        assert panel.wyslij(url, {"wybor": ROBIMY, "osoba": "y"}).status_code == 404, url
    assert Akcja.objects.count() == Okazja.objects.count() == Publikacja.objects.count() == LinkDecyzji.objects.count() == 1
    # cudza okazja i akcja nie dają się podpiąć
    assert "okazja" in panel.wyslij("/akcje/nowa/", {**AKCJA, "okazja": o.pk}).json()["props"]["bledy"]
    assert "akcja" in panel.wyslij("/publikacje/nowa/", {"data": "2027-01-01", "temat": "x", "format": "post", "status": "planowana", "akcja": a.pk}).json()["props"]["bledy"]


def test_akcja_dodaj_zmien_usun(panel, firma):
    r = panel.wyslij("/akcje/nowa/", AKCJA)
    a = Akcja.objects.get()
    assert r.url == f"/akcje/{a.pk}/" and a.firma == firma and a.status == "do_decyzji"
    assert a.termin_decyzji.isoformat() == "2027-01-15"  # 30 dni wcześniej, gdy nie wpisano
    pola = panel.dane(f"/akcje/{a.pk}/edycja/")["wartosci"]
    panel.wyslij(f"/akcje/{a.pk}/edycja/", {**pola, "cena": "220 zł", "status": ROBIMY})
    a.refresh_from_db()
    assert a.cena == "220 zł" and a.miejsca == 20 and a.status == "do_decyzji"  # formularz nie omija decyzji
    panel.wyslij(f"/akcje/{a.pk}/usun/")
    assert not Akcja.objects.exists()


@pytest.mark.parametrize("zle,pole", [({"nazwa": "   "}, "nazwa"), ({"od": ""}, "od"), ({"od": "14.02"}, "od"), ({"do": "2027-02-13"}, "do"),
                                      ({"miejsca": -1}, "miejsca"), ({"miejsca": 10, "minimum": 11}, "minimum"),
                                      ({"termin_decyzji": "2027-03-01"}, "termin_decyzji"), ({"nazwa": "x" * 161}, "nazwa")])
def test_akcja_zle_dane(panel, zle, pole):
    assert pole in panel.wyslij("/akcje/nowa/", {**AKCJA, **zle}).json()["props"]["bledy"]
    assert not Akcja.objects.exists()


def test_okazja_dodaj_zmien_usun(panel, firma):
    panel.wyslij("/okazje/nowa/", {"nazwa": "Dożynki", "od": "2027-08-28", "data_pewna": True})
    o = Okazja.objects.get()
    panel.wyslij(f"/okazje/{o.pk}/", {"nazwa": "Dożynki gminne", "od": "2027-09-04", "data_pewna": False})
    o.refresh_from_db()
    assert o.nazwa == "Dożynki gminne" and o.data_pewna is False
    a = nowa_akcja(firma, okazja=o)
    panel.wyslij(f"/okazje/{o.pk}/usun/")
    a.refresh_from_db()
    assert a.okazja is None  # akcja przeżywa usunięcie okazji


def test_publikacja_od_planu_do_wynikow(panel, firma):
    d = {"data": "2026-12-01", "temat": "Pierogi", "format": "rolka", "status": "planowana"}
    assert "status" in panel.wyslij("/publikacje/nowa/", {**d, "zasieg": 5}).json()["props"]["bledy"]
    panel.wyslij("/publikacje/nowa/", d)
    p = Publikacja.objects.get()
    assert panel.wyslij(f"/publikacje/{p.pk}/wyniki/", {"zasieg": 1}).status_code == 404  # jeszcze nieopublikowana
    panel.wyslij(f"/publikacje/{p.pk}/opublikowana/", {"wroc": "//zly.example"})
    panel.wyslij(f"/publikacje/{p.pk}/wyniki/", {"zasieg": -5, "wyslania": 1, "telefony": 1})
    p.refresh_from_db()
    assert p.zasieg is None
    panel.wyslij(f"/publikacje/{p.pk}/wyniki/", {"zasieg": 2400, "wyslania": 36, "telefony": 0})
    w = panel.dane("/publikacje/?m=2026-12")
    assert w["publikacje"][0]["na_100"] == 1.5 and w["publikacje"][0]["brak_wynikow"] is False and "2400" in w["polecenie"]
    panel.wyslij(f"/publikacje/{p.pk}/usun/")
    assert not Publikacja.objects.exists()


def test_powrot_tylko_w_serwisie(panel, firma):
    p = firma.publikacje.create(data="2026-12-01", temat="x")
    for wroc, cel in (("//zly.example", "/publikacje/"), ("https://zly.example", "/publikacje/"), ("/", "/")):
        assert panel.wyslij(f"/publikacje/{p.pk}/opublikowana/", {"wroc": wroc}).url == cel


def test_wrzucona_wczesniej_dostaje_prawdziwa_date(panel, firma):
    dzis = timezone.localdate()
    p = firma.publikacje.create(data=dzis + timedelta(days=5), temat="x")
    panel.wyslij(f"/publikacje/{p.pk}/opublikowana/")
    p.refresh_from_db()
    assert p.data == dzis


def test_link_do_decyzji_caly_obieg(panel, firma, client):
    panel.wyslij("/linki/nowy/", {"osoba": "Szef"})
    l = LinkDecyzji.objects.get()
    a = nowa_akcja(firma, od=timezone.localdate() + timedelta(days=40), termin_decyzji=timezone.localdate(), uwagi="TAJNE")
    obca = nowa_akcja(nowa_firma("Inna"), od=a.od)
    panel.c.logout()
    url = f"/d/{l.token}/"
    r = client.get(url)
    assert r["Referrer-Policy"] == "no-referrer" and "noindex" in r["X-Robots-Tag"] and "TAJNE" not in r.content.decode()
    assert len(panel.dane(url)["czekaja"]) == 1
    panel.wyslij(url, {"akcja": obca.pk, "wybor": ROBIMY})
    panel.wyslij(url, {"akcja": a.pk, "wybor": "zmiana", "dopisek": " "})
    panel.wyslij(url, {"akcja": "1 OR 1", "wybor": ROBIMY})
    a.refresh_from_db(); obca.refresh_from_db()
    assert a.status == obca.status == "do_decyzji"
    panel.wyslij(url, {"akcja": a.pk, "wybor": ROBIMY})
    a.refresh_from_db()
    d = panel.dane(url)
    assert a.status == ROBIMY and not d["czekaja"] and d["gotowe"][0]["decyzja"]["kto"] == "Szef"
    LinkDecyzji.objects.update(aktywny=False)
    assert panel.dane(url)["link"] is None
    panel.wyslij(url, {"akcja": a.pk, "wybor": "nie_robimy"})
    a.refresh_from_db()
    assert a.status == ROBIMY
    assert panel.dane("/d/zgadywany-token/")["link"] is None


def test_link_zmien_i_usun_zostawia_decyzje(panel, firma):
    l = firma.linki.create(osoba="Szef")
    a = nowa_akcja(firma)
    uslugi.zdecyduj(a, ROBIMY, link=l)
    panel.wyslij(f"/linki/{l.pk}/", {"osoba": "Nowy Szef", "aktywny": False})
    l.refresh_from_db()
    assert (l.osoba, l.aktywny) == ("Nowy Szef", False)
    panel.wyslij(f"/linki/{l.pk}/usun/")
    assert a.decyzje.get().kto == "Szef"


def test_ekrany_otwieraja_sie_puste_i_pelne(panel, firma):
    ekrany = ["/", "/rok/", "/rok/?rok=abc", "/rok/?rok=99999", "/publikacje/", "/publikacje/?m=2027-13", "/publikacje/nowa/?data=zla&akcja=x",
              "/akcje/nowa/?okazja=abc", "/okazje/nowa/", "/ustawienia/"]
    for url in ekrany:
        panel.dane(url)
    panel.wyslij("/okazje/typowe/", {"zestaw": "restauracja", "rok": 2027})
    a = nowa_akcja(firma, start_publikacji="2027-05-05")
    uslugi.rozpisz(a, "swieto", timezone.localdate())
    for url in [*ekrany, "/rok/?rok=2027", f"/akcje/{a.pk}/", f"/akcje/{a.pk}/edycja/", f"/publikacje/{a.publikacje.first().pk}/"]:
        panel.dane(url)
    assert panel.wyslij("/okazje/typowe/", {"zestaw": "restauracja", "rok": "x"}).status_code == 302


def test_wybor_firmy_i_ustawienia(panel, user, firma):
    druga = nowa_firma("Druga")
    druga.czlonkowie.create(user=user)
    panel.wyslij(f"/firma/{druga.pk}/")
    assert panel.dane("/")["firma"]["nazwa"] == "Druga"
    panel.wyslij("/ustawienia/", {"nazwa": "Druga!", "co_mamy": "sala", "przypomnienia": False})
    druga.refresh_from_db(); firma.refresh_from_db()
    assert druga.nazwa == "Druga!" and firma.nazwa == "Karczma Testowa"
    assert druga.czlonkowie.get().przypomnienia is False
    assert "nazwa" in panel.wyslij("/ustawienia/", {"nazwa": ""}).json()["props"]["bledy"]


def test_logowanie_zapisuje_zdarzenia_i_nie_przekierowuje_na_zewnatrz(client, user):
    from conftest import Panel
    p = Panel(client)
    p.wyslij("/logowanie/", {"login": "ola", "haslo": "zle"})
    r = p.wyslij("/logowanie/?next=https://zly.example/", {"login": "ola", "haslo": "haslo-testowe-123"})
    assert r.url == "/" and list(LoginEvent.objects.values_list("event_type", flat=True).order_by("id")) == ["failed", "login"]


def test_konto_bez_firmy_nie_wchodzi(client, db):
    from django.contrib.auth.models import User
    client.force_login(User.objects.create_user("serwis", password="x"))
    assert client.get("/").url == "/logowanie/"


def test_historia_zmian_zna_autora(panel, firma, user):
    panel.wyslij("/akcje/nowa/", AKCJA)
    assert Akcja.objects.get().history.first().history_user == user
