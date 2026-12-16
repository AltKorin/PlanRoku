#!/usr/bin/env bash
# Buduje i uruchamia produkcję (na serwerze, w katalogu projektu).
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] || { echo "Brak .env — skopiuj .env.example do .env i uzupełnij."; exit 1; }
if grep -qE 'example\.com' .env; then echo "W .env zostały wartości z szablonu:"; grep -nE 'example\.com' .env; exit 1; fi
profile=(); [ -f deploy/cloudflared/config.yml ] && profile=(--profile tunnel)
docker compose "${profile[@]}" build
docker compose "${profile[@]}" up -d
for _ in $(seq 1 40); do [ "$(docker compose ps app --format '{{.Health}}')" = healthy ] && break; sleep 3; done
[ "$(docker compose ps app --format '{{.Health}}')" = healthy ] || { docker compose logs --tail 50 app; exit 1; }
docker compose exec -T app python manage.py check --deploy --fail-level ERROR
docker compose ps
echo "Gotowe. Konta klientów nadaje Konto sudomie."
