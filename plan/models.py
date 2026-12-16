import secrets

from django.conf import settings
from django.db import models
from simple_history.models import HistoricalRecords

DO_DECYZJI, ROBIMY, NIE_ROBIMY, ZMIANA = "do_decyzji", "robimy", "nie_robimy", "zmiana"
STATUSY = [(DO_DECYZJI, "Do decyzji"), (ROBIMY, "Robimy"), (NIE_ROBIMY, "Nie robimy"), (ZMIANA, "Do zmiany")]
FORMATY = [("post", "Post"), ("relacja", "Relacja"), ("rolka", "Rolka"), ("karuzela", "Karuzela"), ("grafika", "Grafika")]
PLANOWANA, OPUBLIKOWANA = "planowana", "opublikowana"
STATUSY_PUBLIKACJI = [(PLANOWANA, "Zaplanowana"), (OPUBLIKOWANA, "Opublikowana")]


class Firma(models.Model):
    """Restauracja albo gmina = firma z Konta sudomie. Wszystko w planie należy do jednej firmy."""
    nazwa = models.CharField("nazwa", max_length=120)
    opis = models.CharField("czym się zajmujecie", max_length=300, blank=True)
    kontakt = models.CharField("telefon i adres do postów", max_length=200, blank=True)
    co_mamy = models.TextField("co naprawdę macie", max_length=3000, blank=True)
    firma = models.CharField("firma w Koncie sudomie", max_length=64, unique=True, null=True, blank=True)
    utworzono = models.DateTimeField(auto_now_add=True)
    history = HistoricalRecords()

    class Meta:
        verbose_name_plural = "firmy"

    def __str__(self):
        return self.nazwa


class Czlonek(models.Model):
    """Prowadzący plan. Dostęp nadaje Konto sudomie (synchronizacja przy logowaniu)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="czlonkostwa")
    firma = models.ForeignKey(Firma, on_delete=models.CASCADE, related_name="czlonkowie")
    przypomnienia = models.BooleanField("poniedziałkowy mail", default=True)
    history = HistoricalRecords()

    class Meta:
        verbose_name_plural = "członkowie"
        constraints = [models.UniqueConstraint(fields=["user", "firma"], name="czlonek_unikalny")]


class Okazja(models.Model):
    """Data, która i tak nadejdzie."""
    firma = models.ForeignKey(Firma, on_delete=models.CASCADE, related_name="okazje")
    nazwa = models.CharField("nazwa", max_length=120)
    od = models.DateField("od")
    do = models.DateField("do", null=True, blank=True)
    data_pewna = models.BooleanField("data jest pewna", default=True)
    uwagi = models.CharField("uwagi", max_length=300, blank=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["od", "nazwa"]
        verbose_name_plural = "okazje"

    def __str__(self):
        return f"{self.nazwa} ({self.od})"


class Akcja(models.Model):
    """To, co proponujemy ludziom. Status zmienia wyłącznie uslugi.zdecyduj()."""
    firma = models.ForeignKey(Firma, on_delete=models.CASCADE, related_name="akcje")
    okazja = models.ForeignKey(Okazja, on_delete=models.SET_NULL, null=True, blank=True, related_name="akcje")
    nazwa = models.CharField("nazwa", max_length=160)
    od = models.DateField("od")
    do = models.DateField("do", null=True, blank=True)
    termin_decyzji = models.DateField("decyzja do")
    start_publikacji = models.DateField("start publikacji", null=True, blank=True)
    status = models.CharField("status", max_length=12, choices=STATUSY, default=DO_DECYZJI)
    # karta akcji: z tych ustaleń powstaje treść pierwszego posta
    godziny = models.CharField("godziny", max_length=80, blank=True)
    cena = models.CharField("cena", max_length=120, blank=True)
    co_w_cenie = models.TextField("co gość dostaje", max_length=1000, blank=True)
    miejsca = models.PositiveIntegerField("liczba miejsc", null=True, blank=True)
    minimum = models.PositiveIntegerField("odbędzie się od ilu osób", null=True, blank=True)
    rezerwacje = models.CharField("rezerwacje", max_length=300, blank=True)
    atrakcje = models.CharField("muzyka i atrakcje", max_length=300, blank=True)
    odpowiada = models.CharField("kto odpowiada", max_length=120, blank=True)
    zdjecia = models.CharField("zdjęcia", max_length=300, blank=True)
    uwagi = models.TextField("uwagi", max_length=2000, blank=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["od", "nazwa"]
        verbose_name_plural = "akcje"

    def __str__(self):
        return self.nazwa

    @property
    def koniec(self):
        return self.do or self.od


class LinkDecyzji(models.Model):
    """Adres dla jednego potwierdzającego. Token jawny, bo prowadzący plan musi móc skopiować link ponownie."""
    firma = models.ForeignKey(Firma, on_delete=models.CASCADE, related_name="linki")
    osoba = models.CharField("dla kogo", max_length=80)
    token = models.CharField(max_length=64, unique=True, default=secrets.token_urlsafe, editable=False)
    aktywny = models.BooleanField("działa", default=True)
    utworzono = models.DateTimeField(auto_now_add=True)
    history = HistoricalRecords(excluded_fields=["token"])

    class Meta:
        ordering = ["osoba", "id"]
        verbose_name = "link do decyzji"
        verbose_name_plural = "linki do decyzji"


class Decyzja(models.Model):
    """Niezmienny zapis decyzji razem z kopią ustaleń, których dotyczyła."""
    firma = models.ForeignKey(Firma, on_delete=models.CASCADE, related_name="decyzje")
    akcja = models.ForeignKey(Akcja, on_delete=models.SET_NULL, null=True, related_name="decyzje")
    akcja_nazwa = models.CharField(max_length=160)
    wybor = models.CharField(max_length=12, choices=STATUSY)
    dopisek = models.CharField(max_length=500, blank=True)
    ustalenia = models.JSONField(default=dict)
    link = models.ForeignKey(LinkDecyzji, on_delete=models.SET_NULL, null=True, related_name="decyzje")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name="+")
    kto = models.CharField(max_length=160)
    czas = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]
        verbose_name_plural = "decyzje"

    def save(self, *a, **kw):
        if self.pk:
            raise PermissionError("Decyzja jest niezmienna. Nowa decyzja = nowy wpis.")
        super().save(*a, **kw)

    def delete(self, *a, **kw):
        raise PermissionError("Decyzji nie można usunąć.")


class Publikacja(models.Model):
    """Pojedynczy post, relacja albo rolka. Bez akcji = temat stały."""
    firma = models.ForeignKey(Firma, on_delete=models.CASCADE, related_name="publikacje")
    akcja = models.ForeignKey(Akcja, on_delete=models.SET_NULL, null=True, blank=True, related_name="publikacje")
    data = models.DateField("data")
    temat = models.CharField("temat", max_length=200)
    format = models.CharField("format", max_length=10, choices=FORMATY, default="post")
    tresc = models.TextField("treść", max_length=5000, blank=True)
    status = models.CharField("status", max_length=12, choices=STATUSY_PUBLIKACJI, default=PLANOWANA)
    adres = models.URLField("link do publikacji", max_length=500, blank=True)
    zasieg = models.PositiveIntegerField("zasięg", null=True, blank=True)
    wyslania = models.PositiveIntegerField("wysłania i zapisania", null=True, blank=True)
    telefony = models.PositiveIntegerField("telefony i wiadomości", null=True, blank=True)
    history = HistoricalRecords()

    class Meta:
        ordering = ["data", "id"]
        verbose_name_plural = "publikacje"

    def __str__(self):
        return f"{self.data} {self.temat}"


class Przypomnienie(models.Model):
    """Wysłany poniedziałkowy mail. Unikalność pilnuje, że drugie uruchomienie komendy nie wyśle go ponownie."""
    czlonek = models.ForeignKey(Czlonek, on_delete=models.CASCADE, related_name="+")
    tydzien = models.DateField("poniedziałek tygodnia")
    czas = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "przypomnienia"
        constraints = [models.UniqueConstraint(fields=["czlonek", "tydzien"], name="przypomnienie_raz_w_tygodniu")]
