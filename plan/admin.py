from django.contrib import admin
from simple_history.admin import SimpleHistoryAdmin

from .models import Akcja, Czlonek, Decyzja, Firma, LinkDecyzji, Okazja, Przypomnienie, Publikacja


class TylkoOdczyt(admin.ModelAdmin):
    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Firma)
class FirmaAdmin(SimpleHistoryAdmin):
    list_display = ["nazwa", "firma", "utworzono"]


@admin.register(Czlonek)
class CzlonekAdmin(SimpleHistoryAdmin):
    list_display = ["user", "firma", "przypomnienia"]


@admin.register(Okazja)
class OkazjaAdmin(SimpleHistoryAdmin):
    list_display = ["nazwa", "od", "do", "firma"]
    list_filter = ["firma"]


@admin.register(Akcja)
class AkcjaAdmin(SimpleHistoryAdmin):
    list_display = ["nazwa", "od", "status", "firma"]
    list_filter = ["firma", "status"]
    readonly_fields = ["status"]  # status zmienia tylko decyzja


@admin.register(Publikacja)
class PublikacjaAdmin(SimpleHistoryAdmin):
    list_display = ["data", "temat", "format", "status", "firma"]
    list_filter = ["firma", "status"]


@admin.register(LinkDecyzji)
class LinkAdmin(admin.ModelAdmin):
    list_display = ["osoba", "firma", "aktywny", "utworzono"]


@admin.register(Decyzja)
class DecyzjaAdmin(TylkoOdczyt):
    list_display = ["czas", "akcja_nazwa", "wybor", "kto", "firma"]


@admin.register(Przypomnienie)
class PrzypomnienieAdmin(TylkoOdczyt):
    list_display = ["tydzien", "czlonek", "czas"]
