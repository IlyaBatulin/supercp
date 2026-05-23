#!/usr/bin/env bash
# Терминал 1 (WSL): запуск Django для метрик ЛР11
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"

python3 -m pip install -q -r requirements.txt
export DJANGO_ALLOWED_HOSTS="*"
echo "Django: http://127.0.0.1:8000/"
echo "Метрики: http://127.0.0.1:8000/metrics"
echo "Сделайте 1–2 входа (успех/ошибка) и доступ к узлу — затем смотрите Grafana."
python3 manage.py runserver 0.0.0.0:8000
