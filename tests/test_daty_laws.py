from datetime import date

import pytest
from hypothesis import given, strategies as st

from plan.daty import dane, data_z_reguly, okazje_roku, poniedzialek, termin_pl, wielkanoc

LATA = st.integers(2020, 2100)


@given(LATA)
def test_wielkanoc_to_niedziela_w_dozwolonym_zakresie(rok):
    w = wielkanoc(rok)
    assert w.weekday() == 6 and date(rok, 3, 22) <= w <= date(rok, 4, 25)


@pytest.mark.parametrize("d", [date(2024, 3, 31), date(2025, 4, 20), date(2026, 4, 5), date(2027, 3, 28), date(2038, 4, 25)])
def test_wielkanoc_znane_daty(d):
    assert wielkanoc(d.year) == d


def test_swieta_ruchome_2027():
    assert data_z_reguly("wielkanoc-52", 2027) == date(2027, 2, 4)  # tłusty czwartek
    assert data_z_reguly("wielkanoc+60", 2027) == date(2027, 5, 27)  # Boże Ciało


@given(LATA, st.sampled_from(sorted(dane("okazje"))))
def test_okazje_w_roku_i_koniec_po_poczatku(rok, zestaw):
    for o in okazje_roku(zestaw, rok):
        assert o["od"].year == rok and (o["do"] is None or o["do"] >= o["od"])


@given(st.dates(date(2020, 1, 1), date(2100, 1, 1)))
def test_poniedzialek(d):
    p = poniedzialek(d)
    assert p.weekday() == 0 and 0 <= (d - p).days < 7


def test_termin_po_polsku():
    assert termin_pl(date(2027, 2, 14)) == "nd. 14 lutego"
    assert termin_pl(date(2027, 5, 1), date(2027, 5, 3)) == "1–3 maja"
    assert termin_pl(date(2027, 9, 1), date(2027, 11, 30), rok=True) == "1 września – 30 listopada 2027"
