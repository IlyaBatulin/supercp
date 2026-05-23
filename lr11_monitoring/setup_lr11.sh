#!/usr/bin/env bash
# Запускать в WSL: bash setup_lr11.sh
set -euo pipefail
cd "$(dirname "$0")"

echo "=== ЛР11: Prometheus + Grafana ==="
if ! command -v docker >/dev/null; then
  echo "Docker не найден. Установите Docker в WSL."
  exit 1
fi

docker compose pull
docker compose up -d

echo
echo "Grafana:    http://127.0.0.1:3000  (admin / admin)"
echo "Prometheus: http://127.0.0.1:9090"
echo
docker compose ps

if command -v python3 >/dev/null; then
  REPO_ROOT="$(cd .. && pwd)"
  if [ -f "$REPO_ROOT/scripts/generate_lr11_aut_report.py" ]; then
    if ! python3 -c "import docx" 2>/dev/null; then
      echo "Устанавливаю python-docx для отчёта..."
      python3 -m pip install --user python-docx || pip3 install --user python-docx
    fi
    python3 "$REPO_ROOT/scripts/generate_lr11_aut_report.py"
    cp "$REPO_ROOT/docs/LR11/LR11_AVT_report_Batulin.docx" ./LR11_AVT_report_Batulin.docx 2>/dev/null || true
    echo "Отчёт: $REPO_ROOT/lr11_monitoring/LR11_AVT_report_Batulin.docx"
  fi
fi

echo "Готово. Сделайте скриншоты Grafana для отчёта."
