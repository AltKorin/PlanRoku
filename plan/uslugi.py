"""Reguły planu. Widoki, mail i serwis tylko je wołają.

Prawa (tests/test_uslugi_laws.py):
- status akcji = wybór z jej ostatniej decyzji; nic innego go nie zmienia,
- „zmieńmy” bez dopisku nie przechodzi (nie wiadomo, co zmienić),
- ta sama decyzja powtórzona (podwójne kliknięcie) nie tworzy drugiego wpisu,
- link jednej firmy nie decyduje o akcji innej firmy, unieważniony nie decyduje o niczym,
- zmiana ustaleń po decyzji „robimy” jest zawsze widoczna (zmiany_po_decyzji),
- rozpiska nie planuje niczego w przeszłości, a powtórzona nie dubluje publikacji,
- wynik „na 100 osób” bez zasięgu nie istnieje (nigdy dzielenie przez zero),
- odpowiedź „zmieńmy” jest na pulpicie od razu, niezależnie od terminu decyzji,
- pulpit nie pokazuje publikacji akcji, której nie robimy.
"""
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .daty import dane, dzien_pl, okazje_roku, poniedzialek, termin_pl
from .models import (DO_DECYZJI, NIE_ROBIMY, OPUBLIKOWANA, PLANOWANA, ROBIMY, STATUSY, ZMIANA, Akcja, Czlonek, Decyzja,
                     Firma, Publikacja)

# ustalenia, na które zgadza się potwierdzający: ich zmiana po decyzji wymaga ponownego potwierdzenia
USTALENIA = ["nazwa", "od", "do", "godziny", "cena", "co_w_cenie", "miejsca", "minimum", "rezerwacje", "atrakcje"]


class Odmowa(Exception):
    """Reguła nie pozwala. Treść jest dla użytkownika."""


# ---------- dostęp ----------

def firmy_uzytkownika(user):
    return Firma.objects.filter(czlonkowie__user=user).order_by("nazwa", "id")


def role_z_konta(user, firmy):
    """Hak core_sso przy KAŻDYM logowaniu: firma z Konta = firma w planie. Członkostwa, których nie ma już w Koncie, znikają."""
    ids = []
    for f in firmy:
        firma, _ = Firma.objects.get_or_create(firma=f["id"], defaults={"nazwa": f["nazwa"] or "Moja firma"})
        Czlonek.objects.get_or_create(user=user, firma=firma)
        ids.append(firma.pk)
    Czlonek.objects.filter(user=user, firma__firma__isnull=False).exclude(firma__in=ids).delete()


# ---------- decyzje ----------

def ustalenia(akcja):
    return {p: (v.isoformat() if hasattr(v, "isoformat") else v) for p in USTALENIA for v in [getattr(akcja, p)]}


@transaction.atomic
def zdecyduj(akcja, wybor, dopisek="", *, link=None, user=None):
    """Jedyna droga zmiany statusu. Decyduje link (potwierdzający) albo user (prowadzący plan, np. po rozmowie)."""
    dopisek = (dopisek or "").strip()
    if wybor not in dict(STATUSY) or (link and wybor == DO_DECYZJI):
        raise Odmowa("Wybierz: robimy, nie robimy albo zmieńmy.")
    if link and (not link.aktywny or link.firma_id != akcja.firma_id):
        raise Odmowa("Ten link nie działa. Poproś o nowy.")
    if wybor == ZMIANA and not dopisek:
        raise Odmowa("Napisz, co zmienić.")
    if len(dopisek) > 500:
        raise Odmowa("Dopisek może mieć najwyżej 500 znaków.")
    akcja = Akcja.objects.select_for_update().get(pk=akcja.pk)
    stan = ustalenia(akcja)
    ostatnia = akcja.decyzje.first()
    if ostatnia and (ostatnia.wybor, ostatnia.dopisek, ostatnia.ustalenia, ostatnia.link_id) == (
            wybor, dopisek, stan, link.pk if link else None):
        return ostatnia
    d = Decyzja.objects.create(
        firma_id=akcja.firma_id, akcja=akcja, akcja_nazwa=akcja.nazwa, wybor=wybor, dopisek=dopisek, ustalenia=stan,
        link=link, user=user, kto=link.osoba if link else (user.get_full_name() or user.get_username() if user else "Serwis"))
    akcja.status = wybor
    akcja.save(update_fields=["status"])
    return d


def zmiany_po_decyzji(akcja):
    """Nazwy pól zmienionych od ostatniej decyzji „robimy”; [] = zgoda dotyczy tego, co jest w karcie."""
    if akcja.status != ROBIMY:
        return []
    d = akcja.decyzje.first()
    if not d:
        return []
    teraz = ustalenia(akcja)
    return [Akcja._meta.get_field(p).verbose_name for p in USTALENIA if d.ustalenia.get(p) != teraz[p]]


def akcje_dla_linku(link, dzis):
    """(pilne, później, gotowe): czekające na decyzję z bliskim i dalekim terminem oraz te, o których ten link zdecydował
    w ostatnich 7 dniach (można poprawić). Podział, bo 18 kart naraz na telefonie nikt nie przejrzy."""
    aktualne = [a for a in link.firma.akcje.select_related("okazja").prefetch_related("decyzje") if a.koniec >= dzis]
    od = timezone.now() - timedelta(days=7)
    czekaja = sorted((a for a in aktualne if a.status == DO_DECYZJI or zmiany_po_decyzji(a)),
                     key=lambda a: (a.termin_decyzji, a.od))
    gotowe = [a for a in aktualne if a not in czekaja and (d := a.decyzje.first()) and d.link_id == link.pk and d.czas >= od]
    granica = dzis + timedelta(days=settings.DNI_DLA_LINKU)
    pilne = [a for a in czekaja if a.termin_decyzji <= granica or a.status == ROBIMY]
    return pilne, [a for a in czekaja if a not in pilne], gotowe


# ---------- publikacje ----------

@transaction.atomic
def rozpisz(akcja, schemat, dzis):
    """Publikacje liczone wstecz od daty akcji. Zwraca (dodane, pominięte bo termin minął)."""
    if schemat not in dane("rozpiski"):
        raise Odmowa("Nie ma takiej rozpiski.")
    if akcja.status == NIE_ROBIMY:
        raise Odmowa("Tej akcji nie robimy, więc nie ma czego planować.")
    sa = set(akcja.publikacje.values_list("temat", flat=True))
    dodane, minione = 0, 0
    for p in dane("rozpiski")[schemat]["publikacje"]:
        data = (akcja.koniec if p.get("po") else akcja.od) + timedelta(days=p["dzien"])
        if p["temat"] in sa:
            continue
        if data < dzis:
            minione += 1
            continue
        Publikacja.objects.create(firma_id=akcja.firma_id, akcja=akcja, data=data, temat=p["temat"], format=p["format"])
        dodane += 1
    return dodane, minione


@transaction.atomic
def usun_akcje(akcja):
    """Zaplanowane publikacje znikają z akcją; opublikowane zostają z wynikami jako tematy bez akcji."""
    akcja.publikacje.filter(status=PLANOWANA).delete()
    akcja.delete()


def na_100(p):
    """Wysłania i zapisania na 100 osób, które zobaczyły publikację."""
    if not p.zasieg or p.wyslania is None:
        return None
    return round(100 * p.wyslania / p.zasieg, 1)


def brak_wynikow(p):
    return p.status == OPUBLIKOWANA and None in (p.zasieg, p.wyslania, p.telefony)


# ---------- co czeka (pulpit = mail) ----------

def co_czeka(firma, dzis):
    """{"decyzje", "publikacje", "wyniki"}: to samo widzi pulpit i poniedziałkowy mail."""
    decyzje = [a for a in firma.akcje.prefetch_related("decyzje") if a.koniec >= dzis and (
        a.status == DO_DECYZJI and a.termin_decyzji <= dzis + timedelta(days=settings.DNI_NA_DECYZJE)
        or a.status == ZMIANA  # odpowiedź już przyszła, ruch po stronie prowadzącego
        or zmiany_po_decyzji(a))]
    niedziela = poniedzialek(dzis) + timedelta(days=6)
    publikacje = [p for p in firma.publikacje.filter(status=PLANOWANA, data__lte=niedziela).select_related("akcja")
                  if not (p.akcja and p.akcja.status == NIE_ROBIMY)]
    wyniki = [p for p in firma.publikacje.filter(
        status=OPUBLIKOWANA, data__lte=dzis - timedelta(days=settings.DNI_DO_WYNIKOW),
        data__gte=dzis - timedelta(days=settings.DNI_PAMIETANIA_WYNIKOW)).select_related("akcja") if brak_wynikow(p)]
    return {"decyzje": sorted(decyzje, key=lambda a: (a.termin_decyzji, a.od)), "publikacje": publikacje, "wyniki": wyniki}


def nastepna_decyzja(firma, dzis):
    """Najbliższa decyzja, gdy nic nie jest jeszcze pilne."""
    return firma.akcje.filter(status=DO_DECYZJI, termin_decyzji__gte=dzis).order_by("termin_decyzji", "od").first()


# ---------- okazje ----------

@transaction.atomic
def dodaj_typowe(firma, zestaw, rok):
    """Typowe okazje roku. Powtórzone nie dubluje (nazwa + rok)."""
    if zestaw not in dane("okazje"):
        raise Odmowa("Nie ma takiego zestawu okazji.")
    sa = set(firma.okazje.filter(od__year=rok).values_list("nazwa", flat=True))
    nowe = [o for o in okazje_roku(zestaw, rok) if o["nazwa"] not in sa]
    for o in nowe:
        firma.okazje.create(**o)
    return len(nowe)


# ---------- polecenia do AI ----------

def _firma_opis(f):
    return ". ".join(t.strip().rstrip(".") for t in (f.nazwa, f.opis, f.kontakt) if t.strip())


def polecenie_publikacji(p):
    """Gotowe polecenie: tylko fakty z karty. Czego nie ustalono, jest nazwane, żeby AI tego nie zmyśliło."""
    a, fakty, braki = p.akcja, [], []
    if a:
        fakty.append(f"- co: {a.nazwa}")
        fakty.append(f"- kiedy: {termin_pl(a.od, a.do, rok=True)}")
        for pole in ("godziny", "cena", "co_w_cenie", "miejsca", "rezerwacje", "atrakcje"):
            nazwa, v = Akcja._meta.get_field(pole).verbose_name, getattr(a, pole)
            (fakty if v not in ("", None) else braki).append(f"- {nazwa}: {v}" if v not in ("", None) else nazwa)
    if p.firma.co_mamy.strip():
        fakty.append(f"- co mamy na pewno: {p.firma.co_mamy.strip()}")
    tekst = "\n".join(dane("polecenia")["publikacja"])
    if a and a.status != ROBIMY:
        braki.insert(0, "czy akcja na pewno się odbędzie")
    return tekst.format(
        format={"rolka": "tekst i krótki scenariusz rolki", "relacja": "krótką relację"}.get(p.format, p.get_format_display().lower()),
        firma=_firma_opis(p.firma), temat=p.temat, data=dzien_pl(p.data, rok=True),
        fakty="\n".join(fakty) or "- nic poza tematem; zapytaj mnie o szczegóły, zanim napiszesz",
        braki=("Nieustalone, więc nie pisz o tym i nie zgaduj: " + ", ".join(braki) + ".\n") if braki else "")


def polecenie_wynikow(firma, publikacje, okres, dzis):
    wiersze = [" | ".join(str(x if x is not None else "brak") for x in (
        p.data, p.temat, p.get_format_display(), p.zasieg, p.wyslania, na_100(p), p.telefony)) for p in publikacje]
    terminy = [f"- {termin_pl(a.od, a.do, rok=True)}: {a.nazwa}" + (f", {a.cena}" if a.cena else "")
               for a in firma.akcje.filter(status=ROBIMY, od__gte=dzis, od__lte=dzis + timedelta(days=90))]
    return "\n".join(dane("polecenia")["wyniki"]).format(
        okres=okres, tabela="\n".join(wiersze), firma=_firma_opis(firma),
        terminy="\n".join(terminy) or "- brak potwierdzonych terminów; zaproponuj tematy stałe",
        co_mamy=firma.co_mamy.strip() or "nie wpisano; zapytaj mnie, zanim ułożysz plan")
