"""Wczytuje gotowy plan z pliku JSON do firmy. Powtórzone nie dubluje (nazwa + rok) i nie nadpisuje zmian z panelu.

manage.py wczytaj_plan wejscie/sami-swoi-2027.json --firma <id firmy w planie>
"""
import json
from datetime import date

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from plan.forms import AkcjaForm, OkazjaForm
from plan.models import Firma


class Command(BaseCommand):
    help = __doc__

    def add_arguments(self, parser):
        parser.add_argument("plik")
        parser.add_argument("--firma", type=int, required=True)

    @transaction.atomic
    def handle(self, plik, firma, **kw):
        f = Firma.objects.filter(pk=firma).first()
        if not f:
            raise CommandError("Nie ma takiej firmy.")
        d = json.load(open(plik, encoding="utf-8"))
        for pole, v in d.get("firma", {}).items():
            if pole in ("opis", "kontakt", "co_mamy") and not getattr(f, pole):
                setattr(f, pole, v)
        f.save()
        ile = {"okazje": 0, "akcje": 0}
        for rodzaj, Form in (("okazje", OkazjaForm), ("akcje", AkcjaForm)):
            for w in d.get(rodzaj, []):
                rok = date.fromisoformat(w["od"]).year
                if getattr(f, rodzaj).filter(nazwa=w["nazwa"], od__year=rok).exists():
                    continue
                w = {"data_pewna": True, **w} if rodzaj == "okazje" else dict(w)
                if nazwa := w.pop("okazja", None):
                    w["okazja"] = f.okazje.get(nazwa=nazwa, od__year=rok).pk
                form = Form(w, firma=f)
                if not form.is_valid():
                    raise CommandError(f"{w['nazwa']}: {form.errors.as_json()}")
                form.save()
                ile[rodzaj] += 1
        self.stdout.write(f"Dodano: {ile}")
