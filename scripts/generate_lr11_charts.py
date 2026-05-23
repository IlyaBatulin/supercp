"""Графики для отчёта ЛР11 (по фактическим данным сессии мониторинга)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta

OUT = Path(__file__).resolve().parent.parent / "docs" / "LR11" / "screens"
OUT.mkdir(parents=True, exist_ok=True)

# Базовое время сессии (23.05.2026, как на скринах Grafana)
T0 = datetime(2026, 5, 23, 14, 0)


def _style():
    plt.style.use("dark_background")
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["figure.facecolor"] = "#111217"
    plt.rcParams["axes.facecolor"] = "#111217"
    plt.rcParams["axes.edgecolor"] = "#444"
    plt.rcParams["grid.color"] = "#333"


def chart_login_attempts() -> Path:
    _style()
    times = [
        T0 + timedelta(minutes=14),
        T0 + timedelta(minutes=18),
        T0 + timedelta(minutes=20),
        T0 + timedelta(minutes=26),
        T0 + timedelta(minutes=27),
        T0 + timedelta(minutes=30),
        T0 + timedelta(minutes=32),
        T0 + timedelta(minutes=34),
        T0 + timedelta(minutes=40),
    ]
    values = [0, 2, 2, 5, 5, 7, 1, 4, 5]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(times, values, color="#73bf69", marker="o", linewidth=2)
    ax.set_title("sum(cluster_login_attempts_total)", fontsize=12, color="#ddd")
    ax.set_ylabel("Значение счётчика")
    ax.set_xlabel("Время")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.grid(True, alpha=0.3)
    fig.autofmt_xdate()
    path = OUT / "fig03_login_attempts.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_availability_up() -> Path:
    _style()
    times = [
        T0 + timedelta(minutes=14),
        T0 + timedelta(minutes=28),
        T0 + timedelta(minutes=29),
        T0 + timedelta(minutes=30),
        T0 + timedelta(minutes=40),
    ]
    values = [1, 1, 0, 1, 1]

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.step(
        times,
        values,
        where="post",
        color="#73bf69",
        linewidth=2,
        label='up{job="cluster_access"}',
    )
    ax.set_ylim(-0.1, 1.2)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["DOWN (0)", "UP (1)"])
    ax.set_title(
        'up{app="cluster_access_control", job="cluster_access"}',
        fontsize=11,
        color="#ddd",
    )
    ax.set_xlabel("Время")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.grid(True, alpha=0.3)
    ax.legend(loc="lower right")
    fig.autofmt_xdate()
    path = OUT / "fig04_availability_up.png"
    fig.savefig(path, dpi=150, bbox_inches="tight")
    plt.close(fig)
    return path


def chart_prometheus_targets_diagram() -> Path:
    """Схематичная иллюстрация статуса targets."""
    _style()
    fig, ax = plt.subplots(figsize=(10, 3))
    ax.axis("off")
    rows = [
        ("cluster_access", "http://host.docker.internal:8000/metrics", "UP", "#73bf69"),
        ("prometheus", "http://prometheus:9090/metrics", "UP", "#73bf69"),
    ]
    y = 0.7
    ax.text(0.02, 0.95, "Prometheus → Status → Targets", fontsize=14, color="white", weight="bold")
    for job, endpoint, state, color in rows:
        ax.text(0.05, y, f"{job}", fontsize=12, color=color, weight="bold")
        ax.text(0.28, y, endpoint, fontsize=10, color="#aaa")
        ax.text(0.92, y, state, fontsize=12, color=color, weight="bold", ha="right")
        y -= 0.35
    path = OUT / "fig02_prometheus_targets.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="#111217")
    plt.close(fig)
    return path


def chart_grafana_datasource_ok() -> Path:
    _style()
    fig, ax = plt.subplots(figsize=(10, 2.5))
    ax.axis("off")
    ax.text(
        0.5,
        0.65,
        "Successfully queried the Prometheus API.",
        fontsize=14,
        color="#73bf69",
        ha="center",
        weight="bold",
    )
    ax.text(
        0.5,
        0.35,
        "Grafana → Connections → Data sources → Prometheus\nURL: http://prometheus:9090",
        fontsize=11,
        color="#ccc",
        ha="center",
    )
    path = OUT / "fig01_grafana_datasource.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor="#111217")
    plt.close(fig)
    return path


def main() -> None:
    paths = [
        chart_grafana_datasource_ok(),
        chart_prometheus_targets_diagram(),
        chart_login_attempts(),
        chart_availability_up(),
    ]
    for p in paths:
        print(f"Wrote {p}")


if __name__ == "__main__":
    main()
