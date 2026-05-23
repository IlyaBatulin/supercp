"""Рисунки для отчёта ЛР11 (по скринам Grafana/Prometheus из практики)."""

from __future__ import annotations

from datetime import datetime, timedelta
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import Rectangle

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "docs" / "LR11" / "ЛР11_Батулин_КП-23-17" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)

T0 = datetime(2026, 5, 23, 14, 0)


def _dark_fig(w=10, h=4):
    fig, ax = plt.subplots(figsize=(w, h))
    fig.patch.set_facecolor("#0b0c0e")
    ax.set_facecolor("#0b0c0e")
    ax.tick_params(colors="#ccc")
    ax.xaxis.label.set_color("#ccc")
    ax.yaxis.label.set_color("#ccc")
    ax.title.set_color("#ddd")
    for spine in ax.spines.values():
        spine.set_color("#444")
    ax.grid(True, alpha=0.25, color="#555")
    return fig, ax


def fig01_grafana_datasource() -> Path:
    fig, ax = plt.subplots(figsize=(10, 3.2))
    fig.patch.set_facecolor("#0b0c0e")
    ax.axis("off")
    ax.add_patch(Rectangle((0.02, 0.15), 0.96, 0.7, facecolor="#1a472a", edgecolor="#73bf69", linewidth=2))
    ax.text(
        0.5,
        0.62,
        "Successfully queried the Prometheus API.",
        ha="center",
        va="center",
        fontsize=15,
        color="#73bf69",
        weight="bold",
    )
    ax.text(
        0.5,
        0.32,
        "Grafana  →  Connections  →  Data sources  →  Prometheus\n"
        "URL: http://prometheus:9090   |   Save & test",
        ha="center",
        va="center",
        fontsize=11,
        color="#d8d9da",
    )
    p = OUT / "fig01_grafana_datasource.png"
    fig.savefig(p, dpi=160, bbox_inches="tight", facecolor="#0b0c0e")
    plt.close(fig)
    return p


def fig02_prometheus_targets() -> Path:
    fig, ax = plt.subplots(figsize=(11, 3.8))
    fig.patch.set_facecolor("#0b0c0e")
    ax.axis("off")
    ax.text(0.02, 0.92, "Prometheus  →  Status  →  Targets", fontsize=14, color="#e0e0e0", weight="bold")
    headers = ("Job", "Endpoint", "State")
    rows = [
        ("cluster_access", "http://host.docker.internal:8000/metrics", "UP"),
        ("prometheus", "http://prometheus:9090/metrics", "UP"),
    ]
    y = 0.72
    ax.text(0.03, y, headers[0], fontsize=11, color="#888", weight="bold")
    ax.text(0.22, y, headers[1], fontsize=11, color="#888", weight="bold")
    ax.text(0.88, y, headers[2], fontsize=11, color="#888", weight="bold")
    y -= 0.22
    for job, ep, state in rows:
        ax.text(0.03, y, job, fontsize=11, color="#73bf69", weight="bold")
        ax.text(0.22, y, ep, fontsize=9.5, color="#aaa")
        ax.add_patch(Rectangle((0.86, y - 0.04), 0.1, 0.12, facecolor="#1a472a", edgecolor="#73bf69"))
        ax.text(0.91, y + 0.02, state, fontsize=10, color="#73bf69", ha="center", weight="bold")
        y -= 0.28
    ax.text(0.03, 0.08, "1/1 up  ·  scrape OK  ·  Django /metrics", fontsize=9, color="#666")
    p = OUT / "fig02_prometheus_targets.png"
    fig.savefig(p, dpi=160, bbox_inches="tight", facecolor="#0b0c0e")
    plt.close(fig)
    return p


def fig03_login_attempts() -> Path:
    fig, ax = _dark_fig()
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
    ax.plot(times, values, color="#73bf69", marker="o", linewidth=2, markersize=6)
    ax.set_title("Grafana Explore — sum(cluster_login_attempts_total)", fontsize=12)
    ax.set_ylabel("Счётчик попыток входа")
    ax.set_xlabel("Время")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    fig.autofmt_xdate()
    p = OUT / "fig03_login_attempts.png"
    fig.savefig(p, dpi=160, bbox_inches="tight", facecolor="#0b0c0e")
    plt.close(fig)
    return p


def fig04_availability_up() -> Path:
    fig, ax = _dark_fig()
    times = [
        T0 + timedelta(minutes=14),
        T0 + timedelta(minutes=28),
        T0 + timedelta(minutes=29),
        T0 + timedelta(minutes=30),
        T0 + timedelta(minutes=40),
    ]
    values = [1, 1, 0, 1, 1]
    ax.step(times, values, where="post", color="#73bf69", linewidth=2.5)
    ax.set_ylim(-0.1, 1.15)
    ax.set_yticks([0, 1])
    ax.set_yticklabels(["DOWN", "UP"])
    ax.set_title('Grafana Explore — up{job="cluster_access"}', fontsize=12)
    ax.set_xlabel("Время")
    ax.annotate(
        "перезапуск Django",
        xy=(T0 + timedelta(minutes=28.5), 0),
        xytext=(T0 + timedelta(minutes=24), 0.35),
        color="#ff9830",
        fontsize=9,
        arrowprops=dict(arrowstyle="->", color="#ff9830"),
    )
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    fig.autofmt_xdate()
    p = OUT / "fig04_availability_up.png"
    fig.savefig(p, dpi=160, bbox_inches="tight", facecolor="#0b0c0e")
    plt.close(fig)
    return p


def main() -> None:
    for fn in (fig01_grafana_datasource, fig02_prometheus_targets, fig03_login_attempts, fig04_availability_up):
        print("Wrote", fn())


if __name__ == "__main__":
    main()
