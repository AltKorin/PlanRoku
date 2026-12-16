import json

import pytest
from django.core.management import CommandError, call_command


def test_wczytanie_powtorzone_nie_dubluje_i_nie_nadpisuje(firma, tmp_path):
    f = tmp_path / "plan.json"
    f.write_text(json.dumps({"firma": {"opis": "karczma"}, "okazje": [{"nazwa": "Walentynki", "od": "2027-02-14"}],
                             "akcje": [{"nazwa": "Kolacja", "okazja": "Walentynki", "od": "2027-02-14", "termin_decyzji": "2027-01-15"}]}))
    call_command("wczytaj_plan", str(f), firma=firma.pk)
    a = firma.akcje.get()
    assert a.okazja.nazwa == "Walentynki"
    a.cena = "199 zł"
    a.save()
    call_command("wczytaj_plan", str(f), firma=firma.pk)
    assert firma.akcje.get().cena == "199 zł" and firma.okazje.count() == 1


def test_zly_plik_nic_nie_zapisuje(firma, tmp_path):
    f = tmp_path / "plan.json"
    f.write_text(json.dumps({"okazje": [{"nazwa": "x", "od": "2027-02-14"}], "akcje": [{"nazwa": "", "od": "2027-02-14"}]}))
    with pytest.raises(CommandError):
        call_command("wczytaj_plan", str(f), firma=firma.pk)
    assert not firma.okazje.exists()
