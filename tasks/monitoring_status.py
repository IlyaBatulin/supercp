"""Проверка Prometheus, Grafana и снимок метрик Django."""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from typing import Any


def _get_json(url: str, timeout: float = 4.0) -> tuple[bool, Any, str]:
    try:
        req = urllib.request.Request(url, headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return True, json.loads(body), ""
    except urllib.error.HTTPError as exc:
        return False, None, f"HTTP {exc.code}: {exc.reason}"
    except Exception as exc:  # noqa: BLE001
        return False, None, str(exc)


def _parse_metrics_text(text: str) -> dict[str, float]:
    out: dict[str, float] = {}
    for line in text.splitlines():
        if not line or line.startswith("#"):
            continue
        m = re.match(r"^([a-zA-Z_:][a-zA-Z0-9_:]*)\{?[^}]*\}?\s+([0-9.eE+-]+)$", line)
        if m:
            name, val = m.group(1), float(m.group(2))
            out[name] = out.get(name, 0.0) + val
    return out


def prometheus_url() -> str:
    return os.environ.get("PROMETHEUS_URL", "http://127.0.0.1:9090").rstrip("/")


def grafana_url() -> str:
    # Порт 3001 — чтобы не конфликтовать с другими проектами на :3000
    return os.environ.get("GRAFANA_URL", "http://127.0.0.1:3001").rstrip("/")


def django_metrics_url() -> str:
    port = os.environ.get("PORT", "8000")
    base = os.environ.get("DJANGO_METRICS_BASE", f"http://127.0.0.1:{port}")
    return f"{base.rstrip('/')}/metrics"


def check_prometheus() -> dict[str, Any]:
    ok, data, err = _get_json(f"{prometheus_url()}/api/v1/targets")
    if not ok:
        return {
            "name": "Prometheus",
            "url": prometheus_url(),
            "up": False,
            "detail": err,
            "targets": [],
        }

    targets = []
    cluster_up = None
    for item in data.get("data", {}).get("activeTargets", []):
        job = item.get("labels", {}).get("job", "?")
        health = item.get("health", "unknown")
        target = item.get("discoveredLabels", {}).get("__address__", item.get("scrapeUrl", "?"))
        entry = {"job": job, "health": health, "target": target}
        targets.append(entry)
        if job == "cluster_access":
            cluster_up = health == "up"

    return {
        "name": "Prometheus",
        "url": prometheus_url(),
        "up": True,
        "detail": "Сервер доступен",
        "targets": targets,
        "cluster_access_up": cluster_up,
    }


def check_grafana() -> dict[str, Any]:
    """Только настоящий Grafana SUPERCP (/api/health), не любой сервис на порту."""
    base = grafana_url()
    ok, data, err = _get_json(f"{base}/api/health")
    if ok and isinstance(data, dict) and data.get("version"):
        return {
            "name": "Grafana (SUPERCP)",
            "url": base,
            "up": True,
            "detail": f"Grafana v{data.get('version')}",
            "version": data.get("version"),
            "database": data.get("database"),
        }
    return {
        "name": "Grafana (SUPERCP)",
        "url": base,
        "up": False,
        "detail": err or "Grafana SUPERCP не запущена (docker compose в lr11_monitoring)",
        "version": None,
    }


def fetch_local_metrics() -> dict[str, Any]:
    url = django_metrics_url()
    try:
        with urllib.request.urlopen(url, timeout=4.0) as resp:
            text = resp.read().decode("utf-8", errors="replace")
        parsed = _parse_metrics_text(text)
        return {
            "url": url,
            "up": True,
            "login_granted": parsed.get("cluster_login_attempts_total", 0),
            "node_access": parsed.get("cluster_node_access_attempts_total", 0),
            "denied": parsed.get("cluster_access_denied_total", 0),
            "http_requests": parsed.get("cluster_http_requests_total", 0),
            "raw_lines": len([ln for ln in text.splitlines() if ln and not ln.startswith("#")]),
        }
    except Exception as exc:  # noqa: BLE001
        return {"url": url, "up": False, "detail": str(exc)}


def monitoring_snapshot() -> dict[str, Any]:
    prom = check_prometheus()
    graf = check_grafana()
    metrics = fetch_local_metrics()
    all_ok = prom["up"] and graf["up"] and metrics.get("up", False)
    if prom.get("cluster_access_up") is False:
        all_ok = False
    return {
        "prometheus": prom,
        "grafana": graf,
        "django_metrics": metrics,
        "grafana_dashboard": f"{grafana_url()}/d/lr11-cluster-quality",
        "grafana_explore": f"{grafana_url()}/explore",
        "prometheus_targets": f"{prometheus_url()}/targets",
        "healthy": all_ok,
    }
