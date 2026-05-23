#!/usr/bin/env bash
# Локальная проверка ДЗ11 (запускать в WSL из каталога docker_lr11)
set -euo pipefail

cd "$(dirname "$0")"

echo "=== Задача 0 ==="
if command -v docker-compose >/dev/null 2>&1; then
  echo "WARN: найден старый docker-compose — по заданию его быть не должно"
  docker-compose --version
else
  echo "OK: docker-compose (v1) не найден"
fi
docker compose version

echo "=== Сборка и запуск ==="
docker compose up -d --build

echo "=== Ожидание MySQL (до 60 с) ==="
for i in $(seq 1 12); do
  if docker exec db mysqladmin ping -h 127.0.0.1 -uroot -p"${MYSQL_ROOT_PASSWORD:-YtReWq4321}" --silent 2>/dev/null; then
    echo "MySQL ready"
    break
  fi
  sleep 5
done

echo "=== curl :8090 ==="
curl -L http://127.0.0.1:8090
echo

echo "=== docker ps ==="
docker ps

echo "Готово. SQL: docker exec -it db mysql -uroot -pYtReWq4321"
