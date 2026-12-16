"""Poniedziałkowy mail „co czeka”. Cron na serwerze: poniedziałek 7:00. Bezpieczne przy powtórzeniu: raz na tydzień na osobę.

--podglad = wypisz, co by poszło, i nic nie wysyłaj.
"""
from django.conf import settings
from django.core.mail import send_mail
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from plan.daty import dzien_pl, poniedzialek, termin_pl
from plan.models import Czlonek, Przypomnienie
from plan.uslugi import co_czeka


def tresc(firma, c):
    """(temat, tekst) albo None, gdy nic nie czeka."""
    if not any(c.values()):
        return None
    czesci = []
    if c["decyzje"]:
        czesci.append("DO USTALENIA\n" + "\n".join(
            f"- {a.nazwa} ({termin_pl(a.od, a.do)}), {a.get_status_display().lower()}, termin: {dzien_pl(a.termin_decyzji)}" for a in c["decyzje"]))
    if c["publikacje"]:
        czesci.append("DO OPUBLIKOWANIA W TYM TYGODNIU\n" + "\n".join(f"- {dzien_pl(p.data)}: {p.temat}" + (
            f" ({p.akcja.nazwa})" if p.akcja else "") for p in c["publikacje"]))
    if c["wyniki"]:
        czesci.append("BRAKUJE WYNIKÓW\n" + "\n".join(f"- {dzien_pl(p.data)}: {p.temat}" for p in c["wyniki"]))
    tekst = "\n\n".join(czesci) + f"\n\nOtwórz plan: {settings.ADRES_PUBLICZNY}/\nTen mail wyłączysz w Ustawieniach.\n"
    return f"Plan roku, {firma.nazwa}: co czeka w tym tygodniu", tekst


class Command(BaseCommand):
    help = __doc__

    def add_arguments(self, parser):
        parser.add_argument("--podglad", action="store_true")

    def handle(self, podglad, **kw):
        if not podglad and not settings.POCZTA_GOTOWA:
            raise CommandError("Brak EMAIL_HOST_PASSWORD w .env, przypomnienia nie wyszły.")
        dzis, wyslane, bledy = timezone.localdate(), 0, 0
        for cz in Czlonek.objects.select_related("user", "firma").filter(przypomnienia=True, user__is_active=True).exclude(user__email=""):
            mail = tresc(cz.firma, co_czeka(cz.firma, dzis))
            if not mail:
                continue
            if podglad:
                self.stdout.write(f"--- {mail[0]}\n{mail[1]}")
                continue
            try:
                with transaction.atomic():  # nieudana wysyłka wycofuje wpis, więc następne uruchomienie spróbuje znowu
                    _, nowe = Przypomnienie.objects.get_or_create(czlonek=cz, tydzien=poniedzialek(dzis))
                    if nowe:
                        send_mail(*mail, settings.DEFAULT_FROM_EMAIL, [cz.user.email])
                        wyslane += 1
            except OSError as e:  # w tym smtplib.SMTPException
                bledy += 1
                self.stderr.write(f"Członek {cz.pk}: {e!r}")
        self.stdout.write(f"Wysłane: {wyslane}, błędy: {bledy}")
        if bledy:
            raise CommandError("Część przypomnień nie wyszła.")
