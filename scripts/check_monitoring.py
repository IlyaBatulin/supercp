#!/usr/bin/env python3
"""Проверка цепочки Django → Prometheus → Grafana."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))

try:
    from dotenv import load_dotenv

    load_dotenv(BASE / ".env", encoding="utf-8")
except ImportError:
    pass

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "cont_sc_site.settings")

import django

django.setup()

from tasks.monitoring_status import monitoring_snapshot  # noqa: E402
from tasks.node_servers import probe_all_nodes  # noqa: E402
from tasks.student_auth import supabase_enabled  # noqa: E402


def main() -> None:
    print("=== SUPERCP — проверка мониторинга ===\n")
    snap = monitoring_snapshot()
    print(json.dumps(snap, ensure_ascii=False, indent=2))
    print("\n=== Проверка серверов узлов ===\n")
    for p in probe_all_nodes():
        print(f"  {p['node_id']}: {p.get('endpoint')} -> {p.get('detail')}")
    print(f"\nSupabase: {'включён' if supabase_enabled() else 'выключен (используется .env)'}")
    ok = snap.get("healthy")
    print(f"\nИтог: {'OK' if ok else 'ТРЕБУЕТ ВНИМАНИЯ'}")
    if not snap["prometheus"]["up"]:
        print("  - Запустите Docker Desktop, затем: cd lr11_monitoring && docker compose up -d")
        print("    или: powershell -File scripts/setup_monitoring.ps1")
    if snap["prometheus"].get("cluster_access_up") is False:
        print("  - Django на :8000, затем: docker compose restart prometheus")
        print("  - Проверьте http://127.0.0.1:9090/targets → cluster_access должен быть UP")
    if snap["django_metrics"].get("up") and snap["django_metrics"].get("http_requests", 0) == 0:
        print("  - Метрики Django пустые: войдите на сайт и откройте /nodes/ — счётчики появятся после действий")
    if snap.get("grafana", {}).get("up") and not snap.get("healthy"):
        print("  - Grafana работает, но цепочка неполная — см. targets и /metrics")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
