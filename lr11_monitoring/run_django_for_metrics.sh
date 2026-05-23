#!/usr/bin/env bash
# Терминал 1 (WSL): Django + метрики /metrics для ЛР11
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
VENV="${VENV:-$REPO/.venv}"
PY="$VENV/bin/python"
PIP="$VENV/bin/pip"

ensure_venv() {
  if [ "${RESET_VENV:-0}" = "1" ]; then
    echo "Удаляю старое окружение $VENV"
    rm -rf "$VENV"
  fi

  if [ ! -x "$PY" ]; then
    echo "Создаю venv: $VENV"
    if ! python3 -m venv "$VENV" 2>/dev/null; then
      echo "Нужен пакет python3-venv. Выполните:"
      echo "  sudo apt update && sudo apt install -y python3-venv python3-full"
      exit 1
    fi
    "$PY" -m ensurepip --upgrade 2>/dev/null || true
  fi

  if [ ! -x "$PIP" ]; then
    "$PY" -m ensurepip --upgrade
  fi
}

ensure_venv

if [ ! -f "$REPO/.env" ]; then
  if [ -f "$REPO/.env.example" ]; then
    cp "$REPO/.env.example" "$REPO/.env"
    echo "Создан $REPO/.env из .env.example"
  else
    echo "WARN: нет .env — будут дефолты main.py (operator / SecureLab-2026 / demo-key)"
  fi
fi

# Явная подгрузка для Django (main.py тоже читает .env при import)
set -a
# shellcheck source=/dev/null
source "$REPO/.env" 2>/dev/null || true
set +a

echo "Учётные данные для входа на http://127.0.0.1:8000/:"
echo "  Логин: ${LAB_LOGIN:-operator}"
echo "  Пароль: ${LAB_PASSWORD:-SecureLab-2026}"
echo "  Ключ:   ${SUPERCOMPUTER_ACCESS_KEY:-demo-key}"
echo "  Узел alpha пароль: ${NODE_PASSWORD_ALPHA:-node-alpha-1}"

echo "Установка зависимостей в venv (не в систему)..."
"$PY" -m pip install --upgrade pip
"$PY" -m pip install -r requirements.txt

export DJANGO_ALLOWED_HOSTS="*"
echo "Python: $PY ($("$PY" -V))"
echo "Django:  http://127.0.0.1:8000/"
echo "Метрики: http://127.0.0.1:8000/metrics"
echo "Сделайте вход/узел на сайте — затем дашборд LR11 в Grafana."
exec "$PY" manage.py runserver 0.0.0.0:8000
