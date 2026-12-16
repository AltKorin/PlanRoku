import calendar
import json
from datetime import date, timedelta
from functools import wraps

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Count
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from inertia import render

from . import kalendarz, uslugi
from .daty import MIESIACE, dane, dzien_pl, termin_pl
from .forms import AkcjaForm, FirmaForm, LinkForm, OkazjaForm, PublikacjaForm, WynikForm
from .models import DO_DECYZJI, FORMATY, NIE_ROBIMY, OPUBLIKOWANA, PLANOWANA, ROBIMY, Czlonek, LinkDecyzji


def panel(widok):
    """Zalogowany i przypisany do firmy."""
    @wraps(widok)
    def opakowany(request, *a, **kw):
        if not request.firma:
            logout(request)
            messages.error(request, "To konto nie jest przypisane do żadnej firmy. Poproś właściciela o dostęp w Koncie sudomie.")
            return redirect("logowanie")
        return widok(request, *a, **kw)
    return login_required(opakowany)


def _json(request):
    try:
        d = json.loads(request.body or b"{}")
        return d if isinstance(d, dict) else {}
    except (json.JSONDecodeError, UnicodeDecodeError):
        return {}


def _bledy(form):
    return {pole: " ".join(str(e) for e in lista) for pole, lista in form.errors.items()}


def _iso(d):
    return d.isoformat() if d else ""


def _rok(request, dzis):
    """Rok z ?rok=; domyślnie bieżący, a od października już następny (planujemy przyszłość)."""
    try:
        rok = int(request.GET.get("rok", ""))
        if 2020 <= rok <= 2100:
            return rok
    except ValueError:
        pass
    return dzis.year + (dzis.month >= 10)


# ---------- co widzi przeglądarka ----------

def _okazja(o):
    return {"id": o.pk, "nazwa": o.nazwa, "od": _iso(o.od), "do": _iso(o.do), "termin": termin_pl(o.od, o.do),
            "data_pewna": o.data_pewna, "uwagi": o.uwagi}


def _akcja(a, dzis):
    return {"id": a.pk, "nazwa": a.nazwa, "termin": termin_pl(a.od, a.do), "od": _iso(a.od), "miesiac": a.od.month,
            "status": a.status, "status_nazwa": a.get_status_display(), "okazja": a.okazja.nazwa if a.okazja else None,
            "decyzja_do": dzien_pl(a.termin_decyzji), "po_terminie": a.status != ROBIMY and a.termin_decyzji < dzis,
            "start": dzien_pl(a.start_publikacji) if a.start_publikacji else None, "cena": a.cena, "minela": a.koniec < dzis,
            "zmienione": uslugi.zmiany_po_decyzji(a)}


def _publikacja(p, dzis):
    return {"id": p.pk, "data": _iso(p.data), "dzien": dzien_pl(p.data), "temat": p.temat, "format": p.get_format_display(), "format_id": p.format,
            "akcja": {"id": p.akcja_id, "nazwa": p.akcja.nazwa} if p.akcja else None, "status": p.status,
            "status_nazwa": p.get_status_display(), "adres": p.adres, "zasieg": p.zasieg, "wyslania": p.wyslania,
            "telefony": p.telefony, "na_100": uslugi.na_100(p), "spozniona": p.status == PLANOWANA and p.data < dzis,
            "czeka_na_decyzje": bool(p.akcja and p.akcja.status != ROBIMY and p.status == PLANOWANA),
            "brak_wynikow": uslugi.brak_wynikow(p)}


def _decyzja(d):
    return {"id": d.pk, "wybor": d.wybor, "nazwa": d.get_wybor_display(), "dopisek": d.dopisek, "kto": d.kto,
            "czas": timezone.localtime(d.czas).strftime("%d.%m.%Y, %H:%M"), "z_linku": d.link_id is not None}


def _zajete(firma, od, do):
    lista = kalendarz.zajete(firma, od, do)
    return None if lista is None else [
        {**z, "termin": termin_pl(date.fromisoformat(z["data"]), date.fromisoformat(z["koniec"]))} for z in lista]


def _adres(request, sciezka):
    return (settings.ADRES_PUBLICZNY if not settings.DEBUG else f"{request.scheme}://{request.get_host()}") + sciezka


# ---------- logowanie ----------

def logowanie(request):
    if request.user.is_authenticated:
        return redirect("pulpit")
    bledy = {}
    if request.method == "POST":
        d = _json(request)
        user = authenticate(request, username=str(d.get("login", "")).strip(), password=str(d.get("haslo", "")))
        if user:
            login(request, user)
            nastepny = request.GET.get("next") or ""
            bezpieczny = url_has_allowed_host_and_scheme(nastepny, {request.get_host()}, require_https=request.is_secure())
            return redirect(nastepny if nastepny and bezpieczny else "pulpit")
        bledy["haslo"] = "Zły login albo hasło."
    return render(request, "Logowanie", {"bledy": bledy})


@require_POST
def wyloguj(request):
    logout(request)
    return redirect("logowanie")


@require_POST
@login_required
def wybierz_firme(request, pk):
    get_object_or_404(uslugi.firmy_uzytkownika(request.user), pk=pk)
    request.session["firma"] = pk
    return redirect("pulpit")


# ---------- pulpit i rok ----------

@panel
def pulpit(request):
    dzis = timezone.localdate()
    c = uslugi.co_czeka(request.firma, dzis)
    nadchodza = [a for a in request.firma.akcje.select_related("okazja").prefetch_related("decyzje")
                 .filter(od__lte=dzis + timedelta(days=56)).exclude(status=NIE_ROBIMY) if a.koniec >= dzis]
    return render(request, "Pulpit", {
        "dzis": dzien_pl(dzis, rok=True),
        "decyzje": [_akcja(a, dzis) for a in c["decyzje"]],
        "publikacje": [_publikacja(p, dzis) for p in c["publikacje"]],
        "wyniki": [_publikacja(p, dzis) for p in c["wyniki"]],
        "nadchodza": [_akcja(a, dzis) for a in nadchodza],
        "nastepna": _akcja(n, dzis) if (n := uslugi.nastepna_decyzja(request.firma, dzis)) else None,
        "linki": [{"osoba": l.osoba, "adres": _adres(request, f"/d/{l.token}/")} for l in request.firma.linki.filter(aktywny=True)],
        "pusto": not request.firma.akcje.exists() and not request.firma.okazje.exists(),
        "rok_planu": _rok(request, dzis),
        "zestawy": [{"id": k, "nazwa": v["nazwa"]} for k, v in dane("okazje").items()]})


def _pasek(a, rok):
    """Położenie akcji na osi roku w procentach: start publikacji → koniec akcji oraz termin decyzji."""
    pocz, dni = date(rok, 1, 1), 366 if calendar.isleap(rok) else 365

    def x(d):
        return round(100 * min(max((d - pocz).days, 0), dni) / dni, 2)
    start = min(a.start_publikacji or a.od, a.od)
    return {"od": x(start), "akcja": x(a.od), "do": x(a.koniec + timedelta(days=1)),
            "decyzja": x(a.termin_decyzji) if a.termin_decyzji.year == rok else None}


@panel
def rok(request):
    dzis = timezone.localdate()
    r = _rok(request, dzis)
    akcje = list(request.firma.akcje.select_related("okazja").prefetch_related("decyzje").filter(od__year=r))
    okazje = request.firma.okazje.annotate(ile=Count("akcje")).filter(od__year=r)
    pocz = date(r, 1, 1)
    return render(request, "Rok", {
        "rok": r, "miesiace": MIESIACE,
        "dzis_x": round(100 * (dzis - pocz).days / 365, 2) if dzis.year == r else None,
        "akcje": [{**_akcja(a, dzis), "pasek": _pasek(a, r)} for a in akcje],
        "okazje": [{**_okazja(o), "miesiac": o.od.month, "akcji": o.ile, "minela": (o.do or o.od) < dzis} for o in okazje],
        "zestawy": [{"id": k, "nazwa": v["nazwa"]} for k, v in dane("okazje").items()]})


@require_POST
@panel
def okazje_typowe(request):
    d = _json(request)
    try:
        r = int(d.get("rok"))
        if not 2020 <= r <= 2100:
            raise ValueError
        ile = uslugi.dodaj_typowe(request.firma, d.get("zestaw"), r)
        messages.success(request, f"Dodano okazje: {ile}. Usuń te, które was nie dotyczą." if ile else "Wszystkie typowe okazje już są w planie.")
    except (TypeError, ValueError):
        messages.error(request, "Podaj rok.")
        return redirect("rok")
    except uslugi.Odmowa as e:
        messages.error(request, str(e))
    return redirect(f"/rok/?rok={r}")


# ---------- okazje ----------

def _formularz_okazji(request, o=None):
    bledy = {}
    if request.method == "POST":
        form = OkazjaForm(_json(request), instance=o, firma=request.firma)
        if form.is_valid():
            z = form.save()
            messages.success(request, "Zapisano okazję.")
            return redirect(f"/rok/?rok={z.od.year}")
        bledy = _bledy(form)
        if o:
            o.refresh_from_db()
    return render(request, "OkazjaFormularz", {
        "okazja": _okazja(o) if o else None, "bledy": bledy,
        "akcji": o.akcje.count() if o else 0})


@panel
def okazja_nowa(request):
    return _formularz_okazji(request)


@panel
def okazja(request, pk):
    return _formularz_okazji(request, get_object_or_404(request.firma.okazje, pk=pk))


@require_POST
@panel
def okazja_usun(request, pk):
    o = get_object_or_404(request.firma.okazje, pk=pk)
    r = o.od.year
    o.delete()
    messages.success(request, f"Usunięto okazję „{o.nazwa}”.")
    return redirect(f"/rok/?rok={r}")


# ---------- akcje ----------

POLA_AKCJI = ["nazwa", "godziny", "cena", "co_w_cenie", "rezerwacje", "atrakcje", "odpowiada", "zdjecia", "uwagi"]


def _pola_akcji(a):
    return {**{p: getattr(a, p) for p in POLA_AKCJI}, "okazja": a.okazja_id or "", "od": _iso(a.od), "do": _iso(a.do),
            "termin_decyzji": _iso(a.termin_decyzji), "start_publikacji": _iso(a.start_publikacji),
            "miejsca": a.miejsca if a.miejsca is not None else "", "minimum": a.minimum if a.minimum is not None else ""}


def _formularz_akcji(request, a=None):
    bledy, wartosci = {}, _pola_akcji(a) if a else None
    if request.method == "POST":
        d = _json(request)
        form = AkcjaForm(d, instance=a, firma=request.firma)
        if form.is_valid():
            z = form.save()
            if uslugi.zmiany_po_decyzji(z):
                messages.warning(request, "Zapisano. Ustalenia zmieniły się po decyzji, więc poproś o ponowne potwierdzenie.")
            else:
                messages.success(request, "Zapisano akcję.")
            return redirect("akcja", pk=z.pk)
        bledy = _bledy(form)
    elif not a and (o := request.firma.okazje.filter(pk=request.GET.get("okazja") if request.GET.get("okazja", "").isdigit() else 0).first()):
        wartosci = {**{p: "" for p in POLA_AKCJI}, "okazja": o.pk, "od": _iso(o.od), "do": _iso(o.do), "termin_decyzji": "",
                    "start_publikacji": "", "miejsca": "", "minimum": ""}
    return render(request, "AkcjaFormularz", {
        "id": a.pk if a else None, "wartosci": wartosci, "bledy": bledy, "dni_decyzji": settings.DNI_DECYZJI_DOMYSLNIE,
        "okazje": [{"id": o.pk, "nazwa": f"{o.nazwa} ({termin_pl(o.od, o.do, rok=True)})"} for o in request.firma.okazje.all()]})


@panel
def akcja_nowa(request):
    return _formularz_akcji(request)


@panel
def akcja_edycja(request, pk):
    return _formularz_akcji(request, get_object_or_404(request.firma.akcje, pk=pk))


@panel
def akcja(request, pk):
    dzis = timezone.localdate()
    a = get_object_or_404(request.firma.akcje.select_related("okazja"), pk=pk)
    pub = list(a.publikacje.select_related("akcja"))
    return render(request, "Akcja", {
        "akcja": {**_akcja(a, dzis), "pola": _pola_akcji(a), "termin_rok": termin_pl(a.od, a.do, rok=True)},
        "decyzje": [_decyzja(d) for d in a.decyzje.all()],
        "publikacje": [_publikacja(p, dzis) for p in pub],
        "zaplanowanych": sum(p.status == PLANOWANA for p in pub),
        "rozpiski": [{"id": k, "nazwa": v["nazwa"]} for k, v in dane("rozpiski").items()],
        "linki": [{"osoba": l.osoba, "adres": _adres(request, f"/d/{l.token}/")} for l in request.firma.linki.filter(aktywny=True)],
        "zajete": _zajete(request.firma, a.od, min(a.koniec, a.od + timedelta(days=61)))})


@require_POST
@panel
def akcja_usun(request, pk):
    a = get_object_or_404(request.firma.akcje, pk=pk)
    r = a.od.year
    uslugi.usun_akcje(a)
    messages.success(request, f"Usunięto akcję „{a.nazwa}”.")
    return redirect(f"/rok/?rok={r}")


@require_POST
@panel
def akcja_decyzja(request, pk):
    """Prowadzący wpisuje decyzję z rozmowy albo wysyła akcję ponownie do decyzji."""
    a = get_object_or_404(request.firma.akcje, pk=pk)
    d = _json(request)
    try:
        z = uslugi.zdecyduj(a, d.get("wybor"), str(d.get("dopisek") or ""), user=request.user)
        messages.success(request, "Akcja znów czeka na decyzję." if z.wybor == DO_DECYZJI else f"Zapisano decyzję: {z.get_wybor_display().lower()}.")
    except uslugi.Odmowa as e:
        messages.error(request, str(e))
    return redirect("akcja", pk=pk)


@require_POST
@panel
def akcja_rozpisz(request, pk):
    a = get_object_or_404(request.firma.akcje, pk=pk)
    try:
        dodane, minione = uslugi.rozpisz(a, _json(request).get("schemat"), timezone.localdate())
        tekst = f"Dodano publikacje: {dodane}." if dodane else "Nie ma nic nowego do dodania."
        messages.success(request, tekst + (f" Pominięto {minione}, bo ich termin już minął." if minione else ""))
    except uslugi.Odmowa as e:
        messages.error(request, str(e))
    return redirect("akcja", pk=pk)


# ---------- publikacje ----------

def _miesiac(request, dzis):
    try:
        r, m = map(int, request.GET.get("m", "").split("-"))
        od = date(r, m, 1)
        if not 2020 <= r <= 2100:
            raise ValueError
    except ValueError:
        od = dzis.replace(day=1)
    do = od.replace(day=calendar.monthrange(od.year, od.month)[1])
    return od, do, {"nazwa": f"{MIESIACE[od.month - 1]} {od.year}", "klucz": f"{od:%Y-%m}",
                    "poprzedni": f"{od - timedelta(days=1):%Y-%m}", "nastepny": f"{do + timedelta(days=1):%Y-%m}"}


@panel
def publikacje(request):
    dzis = timezone.localdate()
    od, do, miesiac = _miesiac(request, dzis)
    lista = list(request.firma.publikacje.select_related("akcja", "firma").filter(data__gte=od, data__lte=do))
    opublikowane = [p for p in lista if p.status == OPUBLIKOWANA]
    return render(request, "Publikacje", {
        "miesiac": miesiac, "publikacje": [_publikacja(p, dzis) for p in lista],
        "polecenie": uslugi.polecenie_wynikow(request.firma, opublikowane, miesiac["nazwa"], dzis) if opublikowane else None,
        "zajete": _zajete(request.firma, od, do)})


def _formularz_publikacji(request, p=None):
    bledy = {}
    if request.method == "POST":
        form = PublikacjaForm(_json(request), instance=p, firma=request.firma)
        if form.is_valid():
            z = form.save()
            messages.success(request, "Zapisano publikację.")
            return redirect(f"/publikacje/?m={z.data:%Y-%m}")
        bledy = _bledy(form)
        if p:
            p.refresh_from_db()
    start = {"akcja": request.GET.get("akcja", ""), "data": ""}
    try:
        start["data"] = date.fromisoformat(request.GET.get("data", "")).isoformat()
    except ValueError:
        pass
    return render(request, "PublikacjaFormularz", {
        "id": p.pk if p else None, "bledy": bledy, "start": start,
        "wartosci": {"data": _iso(p.data), "temat": p.temat, "format": p.format, "akcja": p.akcja_id or "", "tresc": p.tresc,
                     "status": p.status, "adres": p.adres, **{k: "" if getattr(p, k) is None else getattr(p, k)
                                                             for k in ("zasieg", "wyslania", "telefony")}} if p else None,
        "ostrzezenie": bool(p and p.akcja and p.akcja.status != ROBIMY and p.status == PLANOWANA),
        "polecenie": uslugi.polecenie_publikacji(p) if p else None,
        "formaty": [{"id": k, "nazwa": v} for k, v in FORMATY],
        "akcje": [{"id": a.pk, "nazwa": f"{a.nazwa} ({termin_pl(a.od, a.do, rok=True)})"} for a in request.firma.akcje.all()]})


@panel
def publikacja_nowa(request):
    return _formularz_publikacji(request)


@panel
def publikacja(request, pk):
    return _formularz_publikacji(request, get_object_or_404(request.firma.publikacje.select_related("akcja", "firma"), pk=pk))


def _wroc(request, domyslnie):
    """Powrót na ekran, z którego kliknięto (pulpit, akcja albo lista). Tylko adres w naszym serwisie."""
    w = str(_json(request).get("wroc") or "")
    return redirect(w if w.startswith("/") and url_has_allowed_host_and_scheme(w, None) else domyslnie)


@require_POST
@panel
def publikacja_opublikowana(request, pk):
    p = get_object_or_404(request.firma.publikacje, pk=pk)
    if p.status != OPUBLIKOWANA:
        p.status = OPUBLIKOWANA
        if p.data > timezone.localdate():
            p.data = timezone.localdate()  # wrzucona wcześniej niż w planie: wyniki liczymy od prawdziwej daty
        p.save()
        messages.success(request, f"Opublikowana: „{p.temat}”. Za tydzień wpisz wyniki.")
    return _wroc(request, "publikacje")


@require_POST
@panel
def publikacja_wyniki(request, pk):
    p = get_object_or_404(request.firma.publikacje, pk=pk, status=OPUBLIKOWANA)
    form = WynikForm(_json(request), instance=p)
    if form.is_valid():
        form.save()
        messages.success(request, f"Zapisano wyniki: „{p.temat}”.")
    else:
        messages.error(request, "Wyniki to liczby całkowite, od zera w górę. Nic nie zapisano.")
    return _wroc(request, "publikacje")


@require_POST
@panel
def publikacja_usun(request, pk):
    p = get_object_or_404(request.firma.publikacje, pk=pk)
    p.delete()
    messages.success(request, f"Usunięto publikację „{p.temat}”.")
    return redirect(f"/publikacje/?m={p.data:%Y-%m}")


# ---------- ustawienia ----------

@panel
def ustawienia(request):
    f, bledy = request.firma, {}
    czlonek = Czlonek.objects.get(user=request.user, firma=f)
    if request.method == "POST":
        d = _json(request)
        form = FirmaForm(d, instance=uslugi.firmy_uzytkownika(request.user).get(pk=f.pk))
        if form.is_valid():
            form.save()
            czlonek.przypomnienia = d.get("przypomnienia") is True
            czlonek.save(update_fields=["przypomnienia"])
            messages.success(request, "Zapisano ustawienia.")
            return redirect("ustawienia")
        bledy = _bledy(form)
    return render(request, "Ustawienia", {
        "wartosci": {"nazwa": f.nazwa, "opis": f.opis, "kontakt": f.kontakt, "co_mamy": f.co_mamy, "przypomnienia": czlonek.przypomnienia},
        "bledy": bledy, "email": request.user.email,
        "linki": [{"id": l.pk, "osoba": l.osoba, "aktywny": l.aktywny, "adres": _adres(request, f"/d/{l.token}/") if l.aktywny else None,
                   "utworzono": timezone.localtime(l.utworzono).strftime("%d.%m.%Y"), "decyzji": l.ile}
                  for l in f.linki.annotate(ile=Count("decyzje"))]})


@require_POST
@panel
def link_zapisz(request, pk=None):
    """Nowy link albo zmiana podpisu / wyłączenie / włączenie istniejącego."""
    l = get_object_or_404(request.firma.linki, pk=pk) if pk else None
    d = _json(request)
    form = LinkForm(d, instance=l, firma=request.firma)
    if not form.is_valid():
        messages.error(request, "Wpisz, dla kogo jest link (najwyżej 80 znaków).")
        return redirect("ustawienia")
    if l and isinstance(d.get("aktywny"), bool):
        form.instance.aktywny = d["aktywny"]
    z = form.save()
    messages.success(request, f"Zapisano link: {z.osoba}." + ("" if z.aktywny else " Ten adres już nie działa."))
    return redirect("ustawienia")


@require_POST
@panel
def link_usun(request, pk):
    l = get_object_or_404(request.firma.linki, pk=pk)
    l.delete()
    messages.success(request, f"Usunięto link: {l.osoba}. Wcześniejsze decyzje zostały w historii.")
    return redirect("ustawienia")


# ---------- link do decyzji (bez konta) ----------

def _karta_dla_linku(a, dzis):
    d = a.decyzje.first()
    return {**_akcja(a, dzis), "termin": termin_pl(a.od, a.do, rok=True), "decyzja": _decyzja(d) if d else None,
            "ustalenia": [{"nazwa": a._meta.get_field(p).verbose_name.capitalize(), "wartosc": str(getattr(a, p))}
                          for p in ("godziny", "cena", "co_w_cenie", "miejsca", "minimum", "rezerwacje", "atrakcje")
                          if getattr(a, p) not in ("", None)]}


def _prywatny(odpowiedz):
    """Adres jest kluczem: nie do wyszukiwarki, nie do pamięci pośredniej, nie do nagłówka Referer."""
    odpowiedz["X-Robots-Tag"] = "noindex, nofollow"
    odpowiedz["Referrer-Policy"] = "no-referrer"
    odpowiedz["Cache-Control"] = "no-store"
    return odpowiedz


def decyzje(request, token):
    dzis = timezone.localdate()
    link = LinkDecyzji.objects.select_related("firma").filter(token=token, aktywny=True).first()
    if not link:
        return _prywatny(render(request, "Decyzje", {"link": None, "czekaja": [], "pozniej": [], "gotowe": []}))
    if request.method == "POST":
        d = _json(request)
        a = link.firma.akcje.filter(pk=d.get("akcja") if isinstance(d.get("akcja"), int) else 0).first()
        try:
            if not a or a.koniec < dzis:
                raise uslugi.Odmowa("Tej akcji nie ma już w planie.")
            uslugi.zdecyduj(a, d.get("wybor"), str(d.get("dopisek") or ""), link=link)
            messages.success(request, f"Zapisane: „{a.nazwa}”.")
        except uslugi.Odmowa as e:
            messages.error(request, str(e))
        return _prywatny(redirect("decyzje", token=token))
    czekaja, pozniej, gotowe = uslugi.akcje_dla_linku(link, dzis)
    return _prywatny(render(request, "Decyzje", {
        "link": {"osoba": link.osoba, "firma": link.firma.nazwa},
        "czekaja": [_karta_dla_linku(a, dzis) for a in czekaja], "pozniej": [_karta_dla_linku(a, dzis) for a in pozniej],
        "gotowe": [_karta_dla_linku(a, dzis) for a in gotowe]}))


def robots(request):
    return HttpResponse("User-agent: *\nDisallow: /\n", content_type="text/plain")
