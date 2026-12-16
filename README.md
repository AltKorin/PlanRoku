# Plan roku

Planowanie marketingu dla małych firm i gmin: okazje roku, akcje, decyzje przez link bez konta, publikacje liczone od daty
wstecz i proste wyniki. Zasada: o akcji piszesz dopiero wtedy, gdy wiadomo, że się odbędzie.

Django 6.1 + Inertia + React/Tailwind/shadcn. SQLite. Słowa: `GLOSSARY.md`.

## Uruchomienie
```
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
(cd frontend && npm ci && npm run build)
.venv/bin/python manage.py migrate
VITE_DEV=0 .venv/bin/python manage.py runserver 8123
.venv/bin/pytest
```
Produkcja: `.env.example` → `.env`, potem `deploy/deploy.sh`.

- Okazje, rozpiski publikacji i polecenia do AI: `plan/dane/*.json`. Nowa branża = nowy zestaw w `okazje.json`.
- Poniedziałkowy mail: `manage.py wyslij_przypomnienia` (cron, poniedziałek 7:00; `--podglad` nic nie wysyła).
- Gotowy plan z pliku: `manage.py wczytaj_plan plik.json --firma <id>`.

## Licencja
MIT, plik `LICENSE`. Prawa: Komorowski & Windorpski sp. z o.o.
