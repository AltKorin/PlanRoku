"""Daty po polsku i okazje liczone z reguł.

Prawa (tests/test_daty_laws.py):
- Wielkanoc to zawsze niedziela między 22 marca a 25 kwietnia,
- okazja z reguły zawsze ma koniec >= początek, a stała data wypada w żądanym roku.
"""
import json
import re
from datetime import date, timedelta
from functools import cache
from pathlib import Path

DANE = Path(__file__).parent / "dane"
DNI = ["pon.", "wt.", "śr.", "czw.", "pt.", "sob.", "nd."]
MIESIACE = ["Styczeń", "Luty", "Marzec", "Kwiecień", "Maj", "Czerwiec", "Lipiec", "Sierpień", "Wrzesień",
            "Październik", "Listopad", "Grudzień"]
MIESIACA = ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września",
            "października", "listopada", "grudnia"]


@cache
def dane(nazwa):
    """Plik z plan/dane/ bez kluczy opisowych. Nie zmieniaj wyniku (pamięć podręczna)."""
    return {k: v for k, v in json.loads((DANE / f"{nazwa}.json").read_text(encoding="utf-8")).items() if k[0] != "_"}


def dzien_pl(d, rok=False):
    return f"{DNI[d.weekday()]} {d.day} {MIESIACA[d.month - 1]}" + (f" {d.year}" if rok else "")


def termin_pl(od, do=None, rok=False):
    if not do or do == od:
        return dzien_pl(od, rok)
    if (od.year, od.month) == (do.year, do.month):
        return f"{od.day}–{do.day} {MIESIACA[od.month - 1]}" + (f" {od.year}" if rok else "")
    return f"{od.day} {MIESIACA[od.month - 1]} – {do.day} {MIESIACA[do.month - 1]}" + (f" {do.year}" if rok else "")


def wielkanoc(rok):
    """Algorytm Meeusa/Jonesa/Butchera (kalendarz gregoriański)."""
    a, b, c = rok % 19, rok // 100, rok % 100
    h = (19 * a + b - b // 4 - (b - (b + 8) // 25 + 1) // 3 + 15) % 30
    k = (32 + 2 * (b % 4) + 2 * (c // 4) - h - c % 4) % 7
    m = (a + 11 * h + 22 * k) // 451
    mies, dzien = divmod(h + k - 7 * m + 114, 31)
    return date(rok, mies, dzien + 1)


def data_z_reguly(regula, rok):
    if m := re.fullmatch(r"wielkanoc([+-]\d+)", regula):
        return wielkanoc(rok) + timedelta(days=int(m[1]))
    return date.fromisoformat(f"{rok}-{regula}")


def okazje_roku(zestaw, rok):
    """Pola Okazji (bez firmy) dla zestawu z dane/okazje.json."""
    return [{"nazwa": o["nazwa"], "od": data_z_reguly(o["od"], rok),
             "do": data_z_reguly(o["do"], rok) if o.get("do") else None,
             "data_pewna": o.get("data_pewna", True), "uwagi": o.get("uwagi", "")}
            for o in dane("okazje")[zestaw]["okazje"]]


def poniedzialek(d):
    return d - timedelta(days=d.weekday())
