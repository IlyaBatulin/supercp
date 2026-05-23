Скриншоты для отчёта ЛР11
========================

В отчёте LR11_AVT_report_Batulin_detailed.docx встроены файлы fig01–fig04.

Чтобы вставить СВОИ скрины из Grafana:
1. Сохраните их с теми же именами (перезаписать):
   fig01_grafana_datasource.png  — Save & test в Grafana
   fig02_prometheus_targets.png  — Prometheus Targets UP
   fig03_login_attempts.png      — график cluster_login_attempts_total
   fig04_availability_up.png     — график up{job="cluster_access"}

2. Пересоберите отчёт:
   cd ~/supercp
   .venv/bin/python scripts/generate_lr11_aut_report.py

3. Откройте:
   lr11_monitoring/LR11_AVT_report_Batulin_detailed.docx
