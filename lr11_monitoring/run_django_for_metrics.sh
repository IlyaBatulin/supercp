#!/usr/bin/env bash
# Терминал 1 (WSL): Django + метрики /metrics для ЛР11
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
VENV="${VENV:-$REPO/.venv}"

if [ ! -d "$VENV" ]; then
  echo "Создаю виртуальное окружение: $VENV"
  python3 -m venv "$VENV"
fi

# shellcheck source=/dev/null
source "$VENV/bin/activate"
python -m pip install -q --upgrade pip
python -m pip install -q -r requirements.txt

export DJANGO_ALLOWED_HOSTS="*"
echo "Python: $(which python)"
echo "Django:  http://127.0.0.1:8000/"
echo "Метрики: http://127.0.0.1:8000/metrics"
echo "Сделайте вход/узел на сайте — затем смотрите дашборд LR11 в Grafana."
python manage.py runserver 0.0.0.0:8000
