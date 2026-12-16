from datetime import date, timedelta
from types import SimpleNamespace

import pytest
from hypothesis import given, settings as hs, strategies as st
from hypothesis.extra.django import TestCase

from plan import uslugi
from plan.daty import dane
from plan.models import DO_DECYZJI, NIE_ROBIMY, OPUBLIKOWANA, ROBIMY, STATUSY, ZMIANA, Decyzja, Publikacja
from tests_pomoc import nowa_akcja, nowa_firma, prowadzacy

DZIS = date(2027, 3, 1)
WYBORY = st.sampled_from([s for s, _ in STATUSY] + ["", None, "tak", "ROBIMY"])


class PrawaDecyzji(TestCase):
    @hs(max_examples=60, deadline=None)
    @given(st.lists(st.tuples(WYBORY, st.sampled_from(["", "  ", "taniej", "x" * 501]), st.booleans()), max_size=6))
    def test_status_to_zawsze_ostatnia_przyjeta_decyzja(self, kroki):
        f = nowa_firma()
        a, link, user = nowa_akcja(f), f.linki.create(osoba="Szef"), prowadzacy(f)
        oczekiwany = DO_DECYZJI
        for wybor, dopisek, z_linku in kroki:
            przed = a.decyzje.count()
            try:
                uslugi.zdecyduj(a, wybor, dopisek, **({"link": link} if z_linku else {"user": user}))
                assert wybor in dict(STATUSY) and not (wybor == ZMIANA and not dopisek.strip())
                oczekiwany = wybor
            except uslugi.Odmowa:
                assert a.decyzje.count() == przed
            a.refresh_from_db()
            assert a.status == oczekiwany
            if a.decyzje.exists():
                assert a.decyzje.first().wybor == a.status


class PrawaRozpiski(TestCase):
    @hs(max_examples=60, deadline=None)
    @given(st.integers(-30, 200), st.integers(0, 30), st.sampled_from(sorted(dane("rozpiski"))))
    def test_nic_w_przeszlosci_i_bez_dubli(self, za_ile, dlugosc, schemat):
        f = nowa_firma()
        od = DZIS + timedelta(days=za_ile)
        a = nowa_akcja(f, od=od, do=od + timedelta(days=dlugosc))
        dodane, minione = uslugi.rozpisz(a, schemat, DZIS)
        assert dodane + minione == len(dane("rozpiski")[schemat]["publikacje"])
        assert a.publikacje.count() == dodane and all(p.data >= DZIS for p in a.publikacje.all())
        assert uslugi.rozpisz(a, schemat, DZIS)[0] == 0 and a.publikacje.count() == dodane


@given(st.none() | st.integers(0, 10**7), st.none() | st.integers(0, 10**6))
def test_na_100_nigdy_nie_dzieli_przez_zero(zasieg, wyslania):
    w = uslugi.na_100(SimpleNamespace(zasieg=zasieg, wyslania=wyslania))
    assert (w is None) == (not zasieg or wyslania is None)
    assert w is None or w >= 0


def test_na_100_jak_w_artykule():
    assert uslugi.na_100(SimpleNamespace(zasieg=2400, wyslania=36)) == 1.5


def test_podwojne_klikniecie_to_jedna_decyzja(firma):
    a, link = nowa_akcja(firma), firma.linki.create(osoba="Szef")
    assert uslugi.zdecyduj(a, ROBIMY, link=link) == uslugi.zdecyduj(a, ROBIMY, link=link)
    assert a.decyzje.count() == 1


def test_link_nie_decyduje_poza_swoja_firma_ani_po_uniewaznieniu(firma):
    a, obcy = nowa_akcja(firma), nowa_firma("Inna").linki.create(osoba="Obcy")
    wylaczony = firma.linki.create(osoba="Szef", aktywny=False)
    for link in (obcy, wylaczony):
        with pytest.raises(uslugi.Odmowa):
            uslugi.zdecyduj(a, ROBIMY, link=link)
    assert not Decyzja.objects.exists()


def test_link_nie_cofa_do_decyzji(firma):
    with pytest.raises(uslugi.Odmowa):
        uslugi.zdecyduj(nowa_akcja(firma), DO_DECYZJI, link=firma.linki.create(osoba="Szef"))


def test_decyzja_niezmienna(firma):
    d = uslugi.zdecyduj(nowa_akcja(firma), ROBIMY, link=firma.linki.create(osoba="Szef"))
    d.wybor = NIE_ROBIMY
    for zakazane in (d.save, d.delete):
        with pytest.raises(PermissionError):
            zakazane()


@pytest.mark.parametrize("pole,wartosc", [("cena", "99 zł"), ("od", date(2027, 5, 27)), ("miejsca", 40)])
def test_zmiana_po_decyzji_jest_widoczna_i_wraca_do_potwierdzenia(firma, pole, wartosc):
    a, link = nowa_akcja(firma, cena="120 zł"), firma.linki.create(osoba="Szef")
    uslugi.zdecyduj(a, ROBIMY, link=link)
    a.refresh_from_db()
    assert uslugi.zmiany_po_decyzji(a) == []
    a.uwagi = "notatka dla siebie"  # nie jest ustaleniem
    a.save()
    assert uslugi.zmiany_po_decyzji(a) == []
    setattr(a, pole, wartosc)
    a.save()
    assert len(uslugi.zmiany_po_decyzji(a)) == 1
    assert uslugi.akcje_dla_linku(link, DZIS)[0] == [a] and a in uslugi.co_czeka(firma, DZIS)["decyzje"]
    uslugi.zdecyduj(a, ROBIMY, link=link)
    assert uslugi.zmiany_po_decyzji(a) == []


def test_link_dzieli_na_pilne_i_pozniej(firma):
    link = firma.linki.create(osoba="Szef")
    blisko = nowa_akcja(firma, termin_decyzji=DZIS + timedelta(days=45))
    daleko = nowa_akcja(firma, termin_decyzji=DZIS + timedelta(days=46))
    nowa_akcja(firma, od=DZIS - timedelta(days=1), termin_decyzji=DZIS - timedelta(days=5))  # minęła
    assert uslugi.akcje_dla_linku(link, DZIS) == ([blisko], [daleko], [])
    assert uslugi.nastepna_decyzja(firma, DZIS) == blisko


def test_usuniecie_akcji_zostawia_opublikowane_i_historie(firma):
    a = nowa_akcja(firma)
    uslugi.zdecyduj(a, ROBIMY, link=firma.linki.create(osoba="Szef"))
    firma.publikacje.create(akcja=a, data=DZIS, temat="plan")
    firma.publikacje.create(akcja=a, data=DZIS, temat="poszło", status=OPUBLIKOWANA, zasieg=10)
    uslugi.usun_akcje(a)
    p = Publikacja.objects.get()
    assert (p.temat, p.akcja, p.zasieg) == ("poszło", None, 10)
    assert Decyzja.objects.get().akcja_nazwa == "Kolacja"


def test_co_czeka(firma):
    blisko = nowa_akcja(firma, nazwa="blisko", termin_decyzji=DZIS + timedelta(days=14))
    nowa_akcja(firma, nazwa="daleko", termin_decyzji=DZIS + timedelta(days=15))
    nowa_akcja(firma, nazwa="minęła", od=DZIS - timedelta(days=1), termin_decyzji=DZIS - timedelta(days=9))
    nie = nowa_akcja(firma, nazwa="nie", termin_decyzji=DZIS, status=NIE_ROBIMY)
    pub = lambda temat, dni, **kw: firma.publikacje.create(temat=temat, data=DZIS + timedelta(days=dni), **kw)  # noqa: E731
    pub("niedziela", 6); pub("następny tydzień", 7); pub("spóźniona", -3); pub("odpuszczona", 0, akcja=nie)
    pub("bez wyników", -7, status=OPUBLIKOWANA, zasieg=5); pub("za świeża", -6, status=OPUBLIKOWANA)
    pub("z wynikami", -8, status=OPUBLIKOWANA, zasieg=0, wyslania=0, telefony=0); pub("dawna", -61, status=OPUBLIKOWANA)
    c = uslugi.co_czeka(firma, DZIS)
    assert c["decyzje"] == [blisko]
    nowa_akcja(firma, nazwa="popraw", od=DZIS + timedelta(days=300), termin_decyzji=DZIS + timedelta(days=200), status=ZMIANA)
    assert [a.nazwa for a in uslugi.co_czeka(firma, DZIS)["decyzje"]] == ["blisko", "popraw"]
    assert [p.temat for p in c["publikacje"]] == ["spóźniona", "niedziela"]
    assert [p.temat for p in c["wyniki"]] == ["bez wyników"]


def test_typowe_okazje_bez_dubli(firma):
    ile = uslugi.dodaj_typowe(firma, "restauracja", 2027)
    assert ile > 10 and uslugi.dodaj_typowe(firma, "restauracja", 2027) == 0 and firma.okazje.count() == ile
    with pytest.raises(uslugi.Odmowa):
        uslugi.dodaj_typowe(firma, "nie-ma", 2027)


def test_polecenie_nazywa_braki_i_nie_zmysla(firma):
    a = nowa_akcja(firma, cena="120 zł {od osoby}")
    p = firma.publikacje.create(akcja=a, data=DZIS, temat="Zapowiedź")
    t = uslugi.polecenie_publikacji(p)
    assert "120 zł {od osoby}" in t and "Nieustalone" in t and "godziny" in t and "czy akcja na pewno się odbędzie" in t
    uslugi.zdecyduj(a, ROBIMY, link=firma.linki.create(osoba="Szef"))
    p.refresh_from_db()
    assert "czy akcja na pewno" not in uslugi.polecenie_publikacji(p)


def test_dostep_z_konta_synchronizuje_firmy(firma, user):
    f = {"id": "uuid-1", "nazwa": "Z Konta", "rola": "prowadzacy"}
    uslugi.role_z_konta(user, [f])
    uslugi.role_z_konta(user, [f])
    assert {x.nazwa for x in uslugi.firmy_uzytkownika(user)} == {"Karczma Testowa", "Z Konta"}
    uslugi.role_z_konta(user, [])
    assert [x.nazwa for x in uslugi.firmy_uzytkownika(user)] == ["Karczma Testowa"]
