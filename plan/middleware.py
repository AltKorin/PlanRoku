from django.conf import settings
from django.contrib import messages
from django.middleware.csrf import get_token
from django.utils.functional import SimpleLazyObject
from inertia import share

from .uslugi import firmy_uzytkownika


def _firma(request):
    """Firma wybrana w sesji, o ile użytkownik nadal do niej należy; inaczej pierwsza."""
    firmy = list(firmy_uzytkownika(request.user))
    wybrana = request.session.get("firma")
    return next((f for f in firmy if f.pk == wybrana), firmy[0] if firmy else None)


class WspolneDaneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        get_token(request)  # ciasteczko XSRF-TOKEN, z którego axios (Inertia) bierze token
        zalogowany = request.user.is_authenticated
        request.firma = SimpleLazyObject(lambda: _firma(request)) if zalogowany else None
        share(request,
              firma=lambda: {"id": request.firma.pk, "nazwa": request.firma.nazwa} if request.firma else None,
              firmy=lambda: [{"id": f.pk, "nazwa": f.nazwa} for f in firmy_uzytkownika(request.user)] if zalogowany else [],
              uzytkownik=lambda: {"nazwa": request.user.get_full_name() or request.user.username} if zalogowany else None,
              komunikaty=lambda: [{"tekst": str(m), "poziom": m.level_tag} for m in messages.get_messages(request)],
              sso=lambda: {"nazwa": settings.OIDC_NAZWA} if settings.OIDC_ISSUER else None)
        return self.get_response(request)
