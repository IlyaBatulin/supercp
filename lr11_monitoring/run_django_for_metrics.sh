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

echo "Установка зависимостей в venv (не в систему)..."
"$PY" -m pip install --upgrade pip
"$PY" -m pip install -r requirements.txt

export DJANGO_ALLOWED_HOSTS="*"
echo "Python: $PY ($("$PY" -V))"
echo "Django:  http://127.0.0.1:8000/"
echo "Метрики: http://127.0.0.1:8000/metrics"
echo "Сделайте вход/узел на сайте — затем дашборд LR11 в Grafana."
exec "$PY" manage.py runserver 0.0.0.0:8000
