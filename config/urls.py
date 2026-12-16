from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path

from plan import views as v

urlpatterns = [
    path("zdrowie/", lambda r: HttpResponse("ok")),
    path("robots.txt", v.robots),
    path("serwis/", admin.site.urls),
    path("logowanie/", v.logowanie, name="logowanie"),
    path("wyloguj/", v.wyloguj, name="wyloguj"),
    path("oidc/", include("core_sso.urls")),
    path("firma/<int:pk>/", v.wybierz_firme, name="wybierz_firme"),
    path("d/<str:token>/", v.decyzje, name="decyzje"),
    path("", v.pulpit, name="pulpit"),
    path("rok/", v.rok, name="rok"),
    path("okazje/typowe/", v.okazje_typowe, name="okazje_typowe"),
    path("okazje/nowa/", v.okazja_nowa, name="okazja_nowa"),
    path("okazje/<int:pk>/", v.okazja, name="okazja"),
    path("okazje/<int:pk>/usun/", v.okazja_usun, name="okazja_usun"),
    path("akcje/nowa/", v.akcja_nowa, name="akcja_nowa"),
    path("akcje/<int:pk>/", v.akcja, name="akcja"),
    path("akcje/<int:pk>/edycja/", v.akcja_edycja, name="akcja_edycja"),
    path("akcje/<int:pk>/usun/", v.akcja_usun, name="akcja_usun"),
    path("akcje/<int:pk>/decyzja/", v.akcja_decyzja, name="akcja_decyzja"),
    path("akcje/<int:pk>/rozpisz/", v.akcja_rozpisz, name="akcja_rozpisz"),
    path("publikacje/", v.publikacje, name="publikacje"),
    path("publikacje/nowa/", v.publikacja_nowa, name="publikacja_nowa"),
    path("publikacje/<int:pk>/", v.publikacja, name="publikacja"),
    path("publikacje/<int:pk>/opublikowana/", v.publikacja_opublikowana, name="publikacja_opublikowana"),
    path("publikacje/<int:pk>/wyniki/", v.publikacja_wyniki, name="publikacja_wyniki"),
    path("publikacje/<int:pk>/usun/", v.publikacja_usun, name="publikacja_usun"),
    path("ustawienia/", v.ustawienia, name="ustawienia"),
    path("linki/nowy/", v.link_zapisz, name="link_nowy"),
    path("linki/<int:pk>/", v.link_zapisz, name="link_zapisz"),
    path("linki/<int:pk>/usun/", v.link_usun, name="link_usun"),
]
