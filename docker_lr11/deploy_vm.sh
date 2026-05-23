#!/usr/bin/env bash
# ДЗ11, задача 4: развёртывание fork-репозитория на облачной ВМ в /opt
set -euo pipefail

REPO_URL="${REPO_URL:-https://github.com/REPLACE_ME/shvirtd-example-python.git}"
APP_DIR="${APP_DIR:-/opt/shvirtd-example-python}"
COMPOSE_FILE="${APP_DIR}/compose.yaml"

echo "[1/8] Установка Docker (если ещё не установлен)"
if ! command -v docker >/dev/null 2>&1; then
  sudo apt-get update
  sudo apt-get install -y ca-certificates curl git
  sudo apt-get install -y docker.io docker-compose-v2 || sudo apt-get install -y docker-compose-plugin
  sudo systemctl enable --now docker
fi

echo "[2/8] Клонирование репозитория в ${APP_DIR}"
sudo mkdir -p /opt
if [ -d "${APP_DIR}/.git" ]; then
  sudo git -C "${APP_DIR}" pull --ff-only
else
  sudo git clone "${REPO_URL}" "${APP_DIR}"
fi

echo "[3/8] Проверка compose-файла"
if [ ! -f "${COMPOSE_FILE}" ]; then
  echo "ERROR: ${COMPOSE_FILE} not found"
  exit 1
fi

echo "[4/8] Остановка предыдущего стека"
sudo docker compose -f "${COMPOSE_FILE}" down || true

echo "[5/8] Сборка и запуск"
cd "${APP_DIR}"
sudo docker compose -f "${COMPOSE_FILE}" up -d --build

echo "[6/8] Ожидание готовности (до 90 с)"
sleep 15
for _ in $(seq 1 15); do
  if curl -fsS -m 3 -L "http://127.0.0.1:8090" >/dev/null 2>&1; then
    break
  fi
  sleep 5
done

echo "[7/8] Проверка HTTP"
curl -L "http://127.0.0.1:8090" || true
echo

echo "[8/8] Пример SQL (подставьте пароль из .env на ВМ)"
echo "docker exec -i db mysql -uroot -p\${MYSQL_ROOT_PASSWORD} -e \"show databases; use virtd; show tables; SELECT * from requests LIMIT 10;\""
