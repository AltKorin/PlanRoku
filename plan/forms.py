from datetime import timedelta

from django import forms
from django.conf import settings

from .models import OPUBLIKOWANA, Akcja, Firma, LinkDecyzji, Okazja, Publikacja


class _WFirmie(forms.ModelForm):
    """Formularz rzeczy należącej do firmy. Powiązania do wyboru tylko z tej samej firmy."""

    def __init__(self, *a, firma, **kw):
        super().__init__(*a, **kw)
        self.firma = firma
        for pole, zbior in (("okazja", "okazje"), ("akcja", "akcje")):
            if pole in self.fields:
                self.fields[pole].queryset = getattr(firma, zbior).all()

    def save(self, commit=True):
        self.instance.firma = self.firma
        return super().save(commit)

    def _koniec_po_poczatku(self, d):
        if d.get("od") and d.get("do") and d["do"] < d["od"]:
            self.add_error("do", "Koniec nie może być przed początkiem.")


class OkazjaForm(_WFirmie):
    class Meta:
        model = Okazja
        fields = ["nazwa", "od", "do", "data_pewna", "uwagi"]

    def clean(self):
        d = super().clean()
        self._koniec_po_poczatku(d)
        return d


class AkcjaForm(_WFirmie):
    class Meta:
        model = Akcja
        fields = ["nazwa", "okazja", "od", "do", "termin_decyzji", "start_publikacji", "godziny", "cena", "co_w_cenie",
                  "miejsca", "minimum", "rezerwacje", "atrakcje", "odpowiada", "zdjecia", "uwagi"]

    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.fields["termin_decyzji"].required = False

    def clean(self):
        d = super().clean()
        self._koniec_po_poczatku(d)
        od = d.get("od")
        if od:
            if not d.get("termin_decyzji") and "termin_decyzji" not in self.errors:
                d["termin_decyzji"] = od - timedelta(days=settings.DNI_DECYZJI_DOMYSLNIE)
            koniec = d.get("do") or od
            for pole in ("termin_decyzji", "start_publikacji"):
                if d.get(pole) and d[pole] > koniec:
                    self.add_error(pole, "Ta data musi być przed końcem akcji.")
        if d.get("miejsca") is not None and d.get("minimum") is not None and d["minimum"] > d["miejsca"]:
            self.add_error("minimum", "Minimum nie może być większe niż liczba miejsc.")
        return d


class PublikacjaForm(_WFirmie):
    class Meta:
        model = Publikacja
        fields = ["data", "temat", "format", "akcja", "tresc", "status", "adres", "zasieg", "wyslania", "telefony"]

    def clean(self):
        d = super().clean()
        if d.get("status") != OPUBLIKOWANA and any(d.get(p) is not None for p in ("zasieg", "wyslania", "telefony")):
            self.add_error("status", "Wyniki wpisujesz po publikacji. Zaznacz „Opublikowana”.")
        return d


class WynikForm(forms.ModelForm):
    class Meta:
        model = Publikacja
        fields = ["zasieg", "wyslania", "telefony"]


class FirmaForm(forms.ModelForm):
    class Meta:
        model = Firma
        fields = ["nazwa", "opis", "kontakt", "co_mamy"]


class LinkForm(_WFirmie):
    class Meta:
        model = LinkDecyzji
        fields = ["osoba"]
