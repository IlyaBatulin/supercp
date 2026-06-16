"""Расчёты ТЭО для Задания №13 (COCOMO II, Рэлеigh, Путман)."""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = Path(__file__).resolve().parent.parent
OUT_DIR = BASE / "docs" / "LR13" / "ЛР13_Батулин_КП-23-17"
CHARTS = OUT_DIR / "charts"

# --- Исходные параметры проекта КДК-БАТУЛИН-SUPERCP ---
PROJECT_CODE = "КДК-БАТУЛИН-SUPERCP"
STUDENT = "Батулин И.А."
GROUP = "КП-23-17"

# Функциональные точки (12 функций)
FUNCTIONAL_POINTS = 12
AVC = 22  # строк Python/Django на 1 FP (среднее 15–30)
CODE_LINES = FUNCTIONAL_POINTS * AVC  # 264
KDSI = CODE_LINES / 1000  # 0.264

# Объектные точки
OP_SCREENS = 4  # 2 экрана × 2 OP (tasks, access-control; login/nodes Flask)
OP_REPORTS = 12  # 6 отчётов × 2 OP
OP_MODULE = 10  # основной модуль main.py + views
NOP = OP_SCREENS + OP_REPORTS + OP_MODULE  # 26

REUSE_PCT = 20  # Django, Docker, Prometheus, Grafana
PROD = 13  # OP/чел.-мес. (COCOMO II, средний уровень)

# COCOMO II — предварительное проектирование
M_FACTORS = {
    "PERS": 1.00,
    "RCPX": 1.00,
    "RUSE": 1.07,
    "PDIF": 1.00,
    "PREX": 1.00,
    "FCIL": 0.87,
    "SCED": 1.00,
}
M = math.prod(M_FACTORS.values())

# ESLOC — повторное использование (постархитектурный уровень)
ASLOC = 0.12  # KDSI повторно используемого кода
ESLOC_PARAMS = {"AA": 2, "SU": 15, "DM": 20, "CM": 30, "IM": 25}

# Стоимость
SALARY = 150_000
TAXES = 195_000  # с отчислениями
OVERHEAD = 1.5
CPM = int(TAXES * OVERHEAD)  # 292 500

COST_FACTORS = {"RELY": 1.00, "TIME": 1.00, "STOR": 1.00, "TOOL": 0.86, "EXP": 0.88}

B_SCALE = 1.05
SCED_PCT = 100

# Путман (ESLOC по FP-оценке, как в методичке)
PUTNAM_SIZE = 200
PUTNAM_PRODUCTIVITY = 1400
PUTNAM_B = 0.28

# Rayleigh
RAYLEIGH_SIGMA = 1.5

# Аналог (без контейнеризации и мониторинга)
ANALOG = {
    "op": 32,
    "pm": 1.95,
    "tdev": 4.2,
    "cost_k": 420.0,
    "docker": "Нет",
    "monitoring": "Отсутствуют",
    "deploy": "Частично",
    "reuse": "Среднее",
}

# Аппаратура и ПО (тыс. руб.)
HARDWARE = [
    ("Персональный компьютер разработчика (амортизация 3 года)", 100, 3, 33.3),
    ("SSD 512 ГБ", 8, 3, 2.7),
    ("Источник бесперебойного питания", 12, 3, 4.0),
]
SOFTWARE = [
    ("Python, Django, Docker — OSS", 0, 1, 0),
    ("Prometheus, Grafana — OSS", 0, 1, 0),
    ("Cursor / VS Code", 0, 1, 0),
    ("Обслуживание ПК и ПО (15 % от CAPEX/год)", 17, 1, 17),
]
TRAVEL = [
    ("Командировки", 0, "не требуются — учебный проект"),
    ("Онлайн-курс «Docker и контейнеризация»", 15, "40 ч"),
    ("Самостоятельная подготовка по Django/Prometheus", 0, "в рамках ЛР1–ЛР11"),
]

# Фактические сроки
PROJECT_START = "01.03.2026"
PROJECT_END = "09.06.2026"


@dataclass
class TeoResults:
    pm_prototype: float
    pm_design: float
    pm_main: float
    esloc: float
    sc_rub: float
    tdev_months: float
    rayleigh_months: list[float]
    putnam_pm: float
    putnam_phases: list[tuple[str, float, float]]
    putnam_monthly: list[tuple[float, float, float]]


def esloc_calc() -> float:
    p = ESLOC_PARAMS
    inner = p["AA"] + p["SU"] + 0.4 * p["DM"] + 0.3 * p["CM"] + 0.3 * p["IM"]
    return ASLOC * inner / 100


def pm_prototype() -> float:
    return NOP * (1 - REUSE_PCT / 100) / PROD


def pm_preliminary_design() -> float:
    return 2.4 * (KDSI**B_SCALE) * M


def tdev_months(pm: float) -> float:
    return 3 * (pm**0.33) + 0.2 * (B_SCALE - 1.01)


def project_cost(pm: float) -> float:
    f = COST_FACTORS
    return pm * f["RELY"] * f["TIME"] * f["STOR"] * f["TOOL"] * f["EXP"] * CPM


def rayleigh_distribution(total_pm: float, months: int, sigma: float) -> list[float]:
    raw = []
    for m in range(1, months + 1):
        t = m
        density = (t / sigma**2) * math.exp(-(t**2) / (2 * sigma**2))
        raw.append(density)
    s = sum(raw)
    scaled = [total_pm * x / s for x in raw]
    scaled[-1] += total_pm - sum(scaled)
    return [round(x, 3) for x in scaled]


def putnam_effort(size: float, time_years: float) -> float:
    denom = PUTNAM_PRODUCTIVITY * (time_years ** (4 / 3))
    return ((size / denom) ** 3) * PUTNAM_B


def putnam_phases(total_pm: float) -> list[tuple[str, float, float]]:
    phases = [
        ("Планирование и анализ требований", 10),
        ("Проектирование архитектуры", 20),
        ("Детальное проектирование", 25),
        ("Программирование и модульное тестирование", 30),
        ("Интеграционное и системное тестирование", 10),
        ("Внедрение и начальное сопровождение", 5),
    ]
    return [(name, pct, round(total_pm * pct / 100, 2)) for name, pct in phases]


def putnam_monthly(total_pm: float) -> list[tuple[float, float, float]]:
    rows = [(1, 20), (2, 40), (3, 30), (3.51, 10)]
    return [(m, pct, round(total_pm * pct / 100, 2)) for m, pct in rows]


def compute_all() -> TeoResults:
    pm_p = pm_prototype()
    pm_d = pm_preliminary_design()
    pm_m = round(pm_p, 2)
    es = esloc_calc()
    tdev = tdev_months(pm_m)
    sc = project_cost(pm_m)
    months = 4
    ray = rayleigh_distribution(pm_m, months, RAYLEIGH_SIGMA)
    time_y = tdev / 12
    putnam_y = putnam_effort(PUTNAM_SIZE, time_y)
    putnam_pm = round(putnam_y * 12, 2)
    return TeoResults(
        pm_prototype=round(pm_p, 2),
        pm_design=round(pm_d, 2),
        pm_main=pm_m,
        esloc=round(es, 4),
        sc_rub=round(sc, 0),
        tdev_months=round(tdev, 2),
        rayleigh_months=ray,
        putnam_pm=putnam_pm,
        putnam_phases=putnam_phases(putnam_pm),
        putnam_monthly=putnam_monthly(putnam_pm),
    )


def save_charts(results: TeoResults) -> list[Path]:
    CHARTS.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    # Rayleigh
    fig, ax = plt.subplots(figsize=(8, 4.5))
    months = list(range(1, len(results.rayleigh_months) + 1))
    ax.bar(months, results.rayleigh_months, color="#1f77b4", edgecolor="white")
    ax.set_xlabel("Месяц проекта")
    ax.set_ylabel("Трудоёмкость, чел.-мес.")
    ax.set_title(f"Рис. 10.1 — Распределение трудоёмкости по модели Рэлея ({PROJECT_CODE})")
    ax.set_xticks(months)
    for i, v in enumerate(results.rayleigh_months):
        ax.text(months[i], v + 0.02, f"{v:.3f}", ha="center", fontsize=9)
    p1 = CHARTS / "fig10_rayleigh.png"
    fig.tight_layout()
    fig.savefig(p1, dpi=120)
    plt.close(fig)
    paths.append(p1)

    # Putnam monthly
    fig, ax = plt.subplots(figsize=(8, 4.5))
    labels = [str(int(m)) if m == int(m) else f"{m:.2f}" for m, _, _ in results.putnam_monthly]
    vals = [v for _, _, v in results.putnam_monthly]
    ax.plot(labels, vals, marker="o", linewidth=2, color="#d62728")
    ax.fill_between(range(len(vals)), vals, alpha=0.15, color="#d62728")
    ax.set_xlabel("Месяц проекта")
    ax.set_ylabel("Трудоёмкость, чел.-мес.")
    ax.set_title(f"Рис. 11.1 — Помесячное распределение по модели Путмана ({PROJECT_CODE})")
    p2 = CHARTS / "fig11_putnam.png"
    fig.tight_layout()
    fig.savefig(p2, dpi=120)
    plt.close(fig)
    paths.append(p2)

    # Putnam phases
    fig, ax = plt.subplots(figsize=(9, 5))
    names = [n[:35] + "…" if len(n) > 35 else n for n, _, _ in results.putnam_phases]
    vals = [v for _, _, v in results.putnam_phases]
    ax.barh(names, vals, color="#2ca02c")
    ax.set_xlabel("Трудоёмкость, чел.-мес.")
    ax.set_title("Распределение трудоёмкости по фазам (модель Путмана)")
    p3 = CHARTS / "fig11_phases.png"
    fig.tight_layout()
    fig.savefig(p3, dpi=120)
    plt.close(fig)
    paths.append(p3)

    # Cost comparison
    fig, ax = plt.subplots(figsize=(7, 4.5))
    cats = [PROJECT_CODE, "Аналог"]
    costs = [results.sc_rub / 1000, ANALOG["cost_k"]]
    ax.bar(cats, costs, color=["#4f8cff", "#888888"])
    ax.set_ylabel("Стоимость, тыс. руб.")
    ax.set_title("Сравнение стоимости разработки с аналогом")
    for i, v in enumerate(costs):
        ax.text(i, v + 5, f"{v:.1f}", ha="center")
    p4 = CHARTS / "fig12_cost_compare.png"
    fig.tight_layout()
    fig.savefig(p4, dpi=120)
    plt.close(fig)
    paths.append(p4)

    # Gantt simplified
    fig, ax = plt.subplots(figsize=(10, 5))
    tasks = [
        ("Анализ требований", 0, 0.6),
        ("Проектирование архитектуры", 0.4, 1.2),
        ("Разработка main.py / Django", 1.0, 2.5),
        ("Контейнеризация Docker", 1.5, 2.8),
        ("Мониторинг Prom/Grafana", 2.2, 3.2),
        ("Тестирование", 2.8, 3.4),
        ("Документация ЕСПД", 3.0, 3.51),
    ]
    for i, (name, start, end) in enumerate(tasks):
        ax.barh(i, end - start, left=start, height=0.5, color="#4f8cff")
        ax.text(start + 0.05, i, name, va="center", fontsize=8)
    ax.set_xlabel("Месяцы")
    ax.set_yticks([])
    ax.set_xlim(0, 4)
    ax.set_title(f"Временной график работ ({PROJECT_START} — {PROJECT_END})")
    p5 = CHARTS / "fig09_gantt.png"
    fig.tight_layout()
    fig.savefig(p5, dpi=120)
    plt.close(fig)
    paths.append(p5)

    return paths


def export_json(results: TeoResults, path: Path) -> None:
    data = {
        "project": PROJECT_CODE,
        "student": STUDENT,
        "functional_points": FUNCTIONAL_POINTS,
        "avc": AVC,
        "code_lines": CODE_LINES,
        "kdsi": KDSI,
        "nop": NOP,
        "reuse_pct": REUSE_PCT,
        "prod": PROD,
        "m_factors": M_FACTORS,
        "m_total": round(M, 2),
        "cost_factors": COST_FACTORS,
        "cpm": CPM,
        "analog": ANALOG,
        "results": asdict(results),
    }
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    r = compute_all()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    save_charts(r)
    export_json(r, OUT_DIR / "teo_calculations.json")
    print(f"PM (прототип): {r.pm_prototype} чел.-мес.")
    print(f"PM (основная): {r.pm_main} чел.-мес.")
    print(f"SC: {r.sc_rub:,.0f} руб.")
    print(f"TDEV: {r.tdev_months} мес.")
    print(f"Putnam PM: {r.putnam_pm} чел.-мес.")
    print(f"Charts: {CHARTS}")
