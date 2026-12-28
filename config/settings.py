"""Plan roku. Konfiguracja z .env (Docker na Proxmoksie), nie z kodu."""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


def env(nazwa, domyslnie=""):
    return os.environ.get(nazwa, domyslnie)


DEBUG = env("DJANGO_DEBUG", "1") == "1"
SECRET_KEY = env("DJANGO_SECRET_KEY", "dev-tylko-lokalnie-nie-na-produkcje")
if not DEBUG and SECRET_KEY.startswith("dev-"):
    raise RuntimeError("Ustaw DJANGO_SECRET_KEY w .env produkcji.")
ALLOWED_HOSTS = [h for h in env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",") if h]
CSRF_TRUSTED_ORIGINS = [h for h in env("DJANGO_CSRF_TRUSTED_ORIGINS").split(",") if h]

KONTO_URL = env("KONTO_URL", "https://konto.sudomie.pl")

INSTALLED_APPS = [
    "jazzmin",  # MUSI być przed django.contrib.admin
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "simple_history",
    "django_vite",
    "inertia",
    "core_audit",
    "core_sso",  # logowanie kontem sudomie (agency-platform-core)
    "plan",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "simple_history.middleware.HistoryRequestMiddleware",  # PO AuthenticationMiddleware
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "inertia.middleware.InertiaMiddleware",
    "plan.middleware.WspolneDaneMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]

DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": Path(env("DJANGO_DB_PATH", str(BASE_DIR / "db.sqlite3"))),
}}

AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator", "OPTIONS": {"min_length": 10}},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
]
LOGIN_URL = "/logowanie/"

LANGUAGE_CODE = "pl"
TIME_ZONE = "Europe/Warsaw"
USE_I18N = True
USE_TZ = True

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "frontend" / "dist"]
STORAGES = {
    "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
    "staticfiles": {"BACKEND": "whitenoise.storage.CompressedStaticFilesStorage"},
}
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Inertia + Vite
INERTIA_LAYOUT = "base.html"
DJANGO_VITE = {"default": {
    "dev_mode": env("VITE_DEV", "1" if DEBUG else "0") == "1",
    "dev_server_port": 5173,
    "manifest_path": BASE_DIR / "frontend" / "dist" / "manifest.json",
}}
# axios w Inertii wysyła token z ciasteczka XSRF-TOKEN w nagłówku X-XSRF-TOKEN (CLAUDE.md)
CSRF_COOKIE_NAME = "XSRF-TOKEN"
# własna nazwa: inne produkty (Grafik…) na tym samym hoście/domenie nie nadpiszą sesji (zgubiony state OIDC)
SESSION_COOKIE_NAME = "planroku_sesja"
CSRF_HEADER_NAME = "HTTP_X_XSRF_TOKEN"

# Za nginx + Cloudflare Tunnel: oba ustawienia razem albo żadne (pętla przekierowań — CLAUDE.md)
if not DEBUG:
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
    SECURE_SSL_REDIRECT = env("DJANGO_SSL_REDIRECT", "1") == "1"
    # healthcheck Dockera pyta http://localhost:8000/zdrowie/ — port wystawiony tylko na 127.0.0.1
    SECURE_REDIRECT_EXEMPT = [r"^zdrowie/$"]
    ALLOWED_HOSTS = [*ALLOWED_HOSTS, "localhost"]
    SESSION_COOKIE_SECURE = CSRF_COOKIE_SECURE = True

JAZZMIN_SETTINGS = {
    "site_title": "Plan roku — serwis",
    "site_header": "Plan roku",
    "site_brand": "Plan roku (serwis)",
    "welcome_sign": "Panel serwisowy — klient pracuje w panelu /",
}

# Bez disable_existing_loggers=False Django wyłącza własne dzienniki i błędy 500 nie trafiają do logów.
LOGGING = {"version": 1, "disable_existing_loggers": False,
           "handlers": {"console": {"class": "logging.StreamHandler"}},
           "root": {"handlers": ["console"], "level": "INFO"}}

# Logowanie przez Konto sudomie (OpenProject #757, https://konto.sudomie.pl/o) — ogólny klient OIDC;
# zmiana dostawcy = zmiana tych zmiennych, bez zmian w kodzie.
# Puste OIDC_ISSUER = przycisku „Zaloguj przez …” nie ma (flaga).
OIDC_ISSUER = env("OIDC_ISSUER").rstrip("/")
OIDC_DISCOVERY_URL = env("OIDC_DISCOVERY_URL") or (OIDC_ISSUER + "/.well-known/openid-configuration/" if OIDC_ISSUER else "")
OIDC_CLIENT_ID = env("OIDC_CLIENT_ID")
OIDC_CLIENT_SECRET = env("OIDC_CLIENT_SECRET")
OIDC_NAZWA = env("OIDC_NAZWA", "Konto sudomie")  # napis na przycisku: „Zaloguj przez …”
SSO_PRODUKT = "planroku"
SSO_FIRMA = ""  # wielofirmowy: firma z Konta = firma w planie
SSO_PO_ZALOGOWANIU = "plan.uslugi.role_z_konta"
SSO_KOMUNIKATY = {
    "brak_dostepu": "Nie masz dostępu do Planu roku. Poproś właściciela firmy o dostęp w Koncie sudomie.",
    "wylaczone": "Twoje konto w Planie roku jest wyłączone. Skontaktuj się z nami.",
}

# Zajęte terminy z Kalendarza przyjęć (klient API w Koncie, scope `api`). Puste = sekcji nie ma (flaga).
KALENDARZ_URL = env("KALENDARZ_URL").rstrip("/")
KONTO_API_CLIENT_ID = env("KONTO_API_CLIENT_ID")
KONTO_API_CLIENT_SECRET = env("KONTO_API_CLIENT_SECRET")
KALENDARZ_TIMEOUT = float(env("KALENDARZ_TIMEOUT", "3"))
KALENDARZ_TTL = int(env("KALENDARZ_TTL", "300"))
KALENDARZ_TTL_BLAD = int(env("KALENDARZ_TTL_BLAD", "60"))

# Reguły planu: ile dni naprzód / wstecz sięga pulpit i poniedziałkowy mail
DNI_NA_DECYZJE = int(env("DNI_NA_DECYZJE", "14"))
DNI_DLA_LINKU = int(env("DNI_DLA_LINKU", "45"))  # dalsze decyzje potwierdzający widzi zwinięte
DNI_DO_WYNIKOW = int(env("DNI_DO_WYNIKOW", "7"))
DNI_PAMIETANIA_WYNIKOW = int(env("DNI_PAMIETANIA_WYNIKOW", "60"))
DNI_DECYZJI_DOMYSLNIE = int(env("DNI_DECYZJI_DOMYSLNIE", "30"))

# Poczta: wartości z .env. Bez hasła maile idą do konsoli (dev), na produkcji komenda odmawia wysyłki.
ADRES_PUBLICZNY = env("ADRES_PUBLICZNY", "http://localhost:8000").rstrip("/")
POCZTA_HASLO = env("EMAIL_HOST_PASSWORD")
POCZTA_GOTOWA = bool(POCZTA_HASLO) or DEBUG
MAILERS = {"default": {
    "BACKEND": "django.core.mail.backends.smtp.EmailBackend",
    "OPTIONS": {"host": env("EMAIL_HOST"), "port": int(env("EMAIL_PORT", "465")), "use_ssl": True,
                "username": env("EMAIL_HOST_USER"), "password": POCZTA_HASLO, "timeout": 20},
} if POCZTA_HASLO else {"BACKEND": "django.core.mail.backends.console.EmailBackend"}}
DEFAULT_FROM_EMAIL = env("DEFAULT_FROM_EMAIL", "Plan roku <no-reply@example.com>")
