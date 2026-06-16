"""Метрики Prometheus для ЛР11 (качество ПС — контроль доступа к кластеру)."""

from __future__ import annotations

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Gauge, Histogram, Info, generate_latest

# Показатели по ГОСТ Р ИСО/МЭК 25010 (приложение к отчёту)
APP_INFO = Info(
    "cluster_app",
    "Программное средство контроля доступа к вычислительному кластеру",
)

HTTP_REQUESTS = Counter(
    "cluster_http_requests_total",
    "Число HTTP-запросов (производительность, эксплуатация)",
    ["method", "endpoint", "status"],
)

REQUEST_LATENCY = Histogram(
    "cluster_http_request_duration_seconds",
    "Время обработки HTTP-запроса, с (производительность)",
    ["method", "endpoint"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)

LOGIN_ATTEMPTS = Counter(
    "cluster_login_attempts_total",
    "Попытки входа в кластер (безопасность, функциональная пригодность)",
    ["result"],
)

NODE_ACCESS = Counter(
    "cluster_node_access_attempts_total",
    "Попытки доступа к узлам кластера (безопасность, надёжность)",
    ["node", "result"],
)

DENY_REASONS = Counter(
    "cluster_access_denied_total",
    "Отказы доступа по причинам (безопасность)",
    ["reason"],
)

NODE_REACHABLE = Gauge(
    "cluster_node_reachable",
    "Доступность реального сервера узла (1=up, 0=down, -1=не настроен)",
    ["node"],
)

SESSION_EVENTS = Counter(
    "cluster_session_events_total",
    "События сессии: истечение по неактивности или абсолютному лимиту",
    ["reason"],
)


def init_app_info(version: str = "1.0") -> None:
    APP_INFO.info(
        {
            "product": "cluster_access_control",
            "framework": "django",
            "version": version,
            "iso25010_focus": "security,reliability,performance",
        }
    )


def metrics_payload() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST
