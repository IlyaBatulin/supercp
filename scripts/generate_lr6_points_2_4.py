from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "LR6_Батулин_КП-23-17"
OUT_DOCX = OUT_DIR / "ЛР6_Батулин_пункты_2_4_структура_код_конфиги.docx"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text(cell, text: str, bold: bool = False, color: str | None = None) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if bold else WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    run.bold = bold
    run.font.name = "Times New Roman"
    run.font.size = Pt(12 if bold else 11)
    if color:
        run.font.color.rgb = RGBColor.from_string(color)


def add_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    for i, header in enumerate(headers):
        set_cell_shading(hdr[i], "1F4E79")
        set_cell_text(hdr[i], header, bold=True, color="FFFFFF")
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            set_cell_text(cells[i], value)
    doc.add_paragraph("")


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.bold = True
    run.font.name = "Times New Roman"
    run.font.size = Pt(18 if level == 1 else 16 if level == 2 else 14)
    run.font.color.rgb = RGBColor(31, 78, 121)
    p.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    p.paragraph_format.space_after = Pt(8)


def add_body(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Inches(0.35)
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_after = Pt(6)
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def add_bullet(doc: Document, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(14)


def add_code(doc: Document, code: str) -> None:
    for line in code.strip("\n").splitlines():
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.25)
        p.paragraph_format.space_after = Pt(0)
        run = p.add_run(line)
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(32, 32, 32)
    doc.add_paragraph("")


def setup_document() -> Document:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.6)

    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(14)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("© Н.В. Корнеев, 2025")
    run.font.name = "Times New Roman"
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(100, 100, 100)
    return doc


def title_page(doc: Document) -> None:
    for text, size, bold in [
        ("Министерство науки и высшего образования Российской Федерации", 14, False),
        ("РГУ нефти и газа (НИУ) имени И.М. Губкина", 14, False),
        ("Кафедра безопасности информационных технологий", 14, False),
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold

    doc.add_paragraph("")
    doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Лабораторная работа №6")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(20)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Пункты 2–4 индивидуального задания")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(18)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(
        "Контейнер обеспечения безопасности SUPERCP для контроля доступа "
        "к вычислительным ресурсам суперкомпьютера"
    )
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)

    doc.add_paragraph("")
    doc.add_paragraph("")
    for text in [
        "Выполнил студент группы КП-23-17",
        "Батулин И.И.",
        "Проверил д.т.н., профессор",
        "Корнеев Н.В.",
    ]:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(14)

    doc.add_paragraph("")
    doc.add_paragraph("")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Москва 2026")
    r.font.name = "Times New Roman"
    r.font.size = Pt(14)
    doc.add_page_break()


def add_project_structure(doc: Document) -> None:
    add_heading(doc, "2. Структура папок проекта контейнера безопасности", 1)
    add_body(
        doc,
        "Проект SUPERCP представляет собой контейнер обеспечения безопасности, "
        "предназначенный для предварительного контроля доступа к вычислительным "
        "ресурсам университетского суперкомпьютера. Структура проекта разделена "
        "на несколько логических контуров: прикладной Django-контур, контур "
        "пользовательского интерфейса, контур мониторинга, контур Supabase, "
        "контур локального хранения и контур документации.",
    )

    add_heading(doc, "2.1 Корневой каталог проекта", 2)
    add_table(
        doc,
        ["Элемент", "Тип", "Содержание и назначение"],
        [
            [".env", "конфигурация", "Локальные параметры запуска: логины, пароли, ключи, Supabase, Prometheus, Grafana, сессии."],
            [".env.example", "шаблон", "Пример переменных окружения без привязки к конкретной машине."],
            [".replit", "конфигурация Replit", "Команда запуска, workflow, модули среды и проброс порта 8000."],
            ["replit.nix", "конфигурация Nix", "Системные зависимости Replit: Python, pip, Node.js, bash."],
            ["main.py", "модуль логики", "Проверка логина, пароля, суперключа и паролей узлов alpha/beta/gamma."],
            ["manage.py", "Django entrypoint", "Запуск сервера, миграции, системные проверки."],
            ["db.sqlite3", "локальная БД", "Сессии Django, миграции, локальный журнал аудита."],
            ["requirements.txt", "зависимости", "Python-пакеты проекта."],
            ["ARCHITECTURE_SCHEME_PROMPT.md", "документация", "Описание архитектурной схемы для генерации диаграммы."],
        ],
    )

    add_heading(doc, "2.2 Каталог cont_sc_site", 2)
    add_body(doc, "Каталог cont_sc_site является конфигурационным каталогом Django-проекта.")
    add_table(
        doc,
        ["Файл", "Назначение"],
        [
            ["settings.py", "Настройки Django: приложения, middleware, SQLite, static files, сессии, CSRF, security headers."],
            ["urls.py", "Корневая маршрутизация проекта, подключение tasks.urls и редирект старого /access-control/."],
            ["wsgi.py", "Точка входа WSGI для запуска через совместимый сервер."],
            ["asgi.py", "Точка входа ASGI для асинхронного режима."],
        ],
    )

    add_heading(doc, "2.3 Каталог tasks", 2)
    add_body(doc, "Каталог tasks является основным Django-приложением контейнера безопасности.")
    add_table(
        doc,
        ["Файл/папка", "Содержание"],
        [
            ["views.py", "Основные HTTP-обработчики: вход, узлы, админ-панель, API статуса, /metrics, CSRF failure."],
            ["student_auth.py", "Проверка пользователей через Supabase students или .env fallback."],
            ["audit.py", "Запись событий в SQLite и Supabase access_audit."],
            ["security_middleware.py", "Контроль неактивности, абсолютного срока сессии и security headers."],
            ["login_guard.py", "Ограничение попыток входа; в стенде отключено LOGIN_MAX_ATTEMPTS=0."],
            ["metrics.py", "Prometheus-метрики cluster_*."],
            ["node_servers.py", "Проверка реальных VPS-узлов при наличии NODE_*_HOST."],
            ["monitoring_status.py", "Проверка состояния Prometheus, Grafana и Django /metrics."],
            ["models.py", "Модель AccessAuditLog для локального аудита."],
            ["admin.py", "Регистрация журнала аудита в Django Admin."],
            ["templates/tasks/", "HTML-шаблоны входа, узлов и операционной панели."],
            ["static/tasks/css/", "CSS пользовательского интерфейса и админ-панели."],
        ],
    )

    add_heading(doc, "2.4 Каталог frontend", 2)
    add_body(
        doc,
        "Каталог frontend содержит Vite/React-сборку визуального Lightfall-фона "
        "главной страницы. Он отделён от Django-логики и используется как слой "
        "пользовательского интерфейса.",
    )
    add_table(
        doc,
        ["Файл", "Назначение"],
        [
            ["package.json", "Node.js зависимости и команды сборки."],
            ["vite.config.js", "Конфигурация Vite."],
            ["src/Lightfall.jsx", "React-компонент визуального эффекта."],
            ["src/login-entry.jsx", "Точка входа frontend-сборки."],
            ["src/Lightfall.css", "Стили Lightfall-фона."],
        ],
    )

    add_heading(doc, "2.5 Каталог lr11_monitoring", 2)
    add_body(doc, "Каталог lr11_monitoring содержит Docker-контур наблюдаемости Prometheus/Grafana.")
    add_table(
        doc,
        ["Файл/папка", "Назначение"],
        [
            ["docker-compose.yml", "Запуск контейнеров lr11-prometheus и lr11-grafana."],
            ["prometheus/prometheus.yml", "Сбор метрик с http://host.docker.internal:8000/metrics."],
            ["grafana/provisioning/datasources/prometheus.yml", "Автоматическое подключение Prometheus datasource."],
            ["grafana/provisioning/dashboards/cluster_quality.json", "Дашборд качества и безопасности SUPERCP."],
            ["RUN_WINDOWS.txt", "Инструкция запуска мониторинга на Windows."],
        ],
    )

    add_heading(doc, "2.6 Каталог scripts и документация", 2)
    add_table(
        doc,
        ["Путь", "Назначение"],
        [
            ["scripts/check_monitoring.py", "Проверка цепочки Django → Prometheus → Grafana."],
            ["scripts/check_login_env.py", "Проверка текущих логинов/ключей из .env."],
            ["scripts/setup_monitoring.ps1", "Автоматизированный запуск мониторинга на Windows."],
            ["scripts/supabase_students.sql", "SQL-схема таблицы students."],
            ["docs/LR6_Батулин_КП-23-17/", "Документы ЛР6 и ЕСПД."],
            ["screenshots_doklad/", "Скриншоты для доклада и презентации."],
        ],
    )


def add_code_analysis(doc: Document) -> None:
    add_page_break = doc.add_page_break
    add_page_break()
    add_heading(doc, "3. Разбор кода основных файлов на функциональные части", 1)
    add_body(
        doc,
        "В данном разделе основные файлы контейнера безопасности разобраны на "
        "функциональные блоки. Каждый блок назван по выполняемому назначению: "
        "блок ввода данных, блок проверки доступа, блок управления сессией, "
        "блок аудита, блок мониторинга и блок вывода данных.",
    )

    add_heading(doc, "3.1 Файл tasks/views.py", 2)
    add_body(doc, "Файл tasks/views.py является главным файлом веб-логики Django-приложения.")
    add_heading(doc, "Блок 1. Подключение библиотек и модулей проекта", 3)
    add_code(
        doc,
        """
# Блок подключения библиотек и внутренних модулей
import logging
import os
import time
from typing import Any

from django import get_version
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

import main as lab

from .audit import log_access_event, recent_audit
from .metrics import DENY_REASONS, LOGIN_ATTEMPTS, NODE_ACCESS, NODE_REACHABLE
from .student_auth import verify_student
""",
    )
    add_body(
        doc,
        "В этом блоке подключаются системные библиотеки, HTTP-классы Django, "
        "функции render/redirect и внутренние модули проекта. Модуль main "
        "содержит предметную логику проверки доступа, audit отвечает за "
        "журналирование, metrics — за Prometheus-метрики, student_auth — за "
        "проверку пользователей через Supabase.",
    )

    add_heading(doc, "Блок 2. Блок контроля доступа по сессии и роли", 3)
    add_code(
        doc,
        """
# Блок контроля доступа
def _require_login(request: HttpRequest) -> HttpResponse | None:
    if not request.session.get("logged_in"):
        return redirect("tasks_index")
    return None

def _require_admin(request: HttpRequest) -> HttpResponse | None:
    redir = _require_login(request)
    if redir:
        return redir
    if not request.session.get("is_admin"):
        return redirect("nodes")
    return None
""",
    )
    add_body(
        doc,
        "Функция _require_login не допускает неавторизованного пользователя "
        "к защищённым страницам. Функция _require_admin дополнительно проверяет "
        "признак is_admin в серверной сессии. Благодаря этому студент не может "
        "открыть admin-panel, а администратор не смешивается с пользовательским "
        "режимом работы узлов.",
    )

    add_heading(doc, "Блок 3. Блок проверки учётных данных", 3)
    add_code(
        doc,
        """
# Блок проверки логина, пароля, суперключа и роли
def _authenticate(login: str, password: str, key: str, role: str, stats: dict[str, Any]) -> bool:
    rec = verify_student(login, password, key, role)
    if rec:
        stats["granted"] = int(stats.get("granted", 0)) + 1
        return True
    lab.try_access(LOG, login, password, key, stats)
    return False
""",
    )
    add_body(
        doc,
        "Сначала выполняется проверка через verify_student, то есть через "
        "Supabase или fallback. При успешной проверке увеличивается счётчик "
        "успешных входов. Если Supabase-запись не найдена, вызывается "
        "try_access из main.py, что сохраняет автономность приложения.",
    )

    add_heading(doc, "Блок 4. Блок создания защищённой сессии", 3)
    add_code(
        doc,
        """
# Блок управления сессией
def _establish_session(request: HttpRequest, login: str, role: str) -> None:
    request.session.cycle_key()
    now = time.time()
    request.session["logged_in"] = True
    request.session["is_admin"] = role == "admin"
    request.session["user_login"] = login.strip()
    request.session["login_at"] = now
    request.session["last_activity"] = now
    request.session.modified = True
""",
    )
    add_body(
        doc,
        "Вызов cycle_key() предотвращает атаку session fixation: после входа "
        "идентификатор сессии меняется. Поля login_at и last_activity нужны "
        "для контроля абсолютного срока сессии и времени неактивности.",
    )

    add_heading(doc, "Блок 5. Блок ввода данных со страницы входа", 3)
    add_code(
        doc,
        """
# Блок ввода данных
if request.method == "POST":
    role = (request.POST.get("role") or "user").strip().lower()
    login = request.POST.get("login", "")
    password = request.POST.get("password", "")
    key = request.POST.get("key", "")
""",
    )
    add_body(
        doc,
        "Этот блок получает данные из POST-формы: роль, логин, пароль и "
        "суперключ доступа. Именно суперключ моделирует ежедневный ключ допуска "
        "к вычислительным ресурсам вуза.",
    )

    add_heading(doc, "Блок 6. Блок доступа к вычислительным узлам", 3)
    add_code(
        doc,
        """
# Блок доступа к узлам
if action == "node":
    node_id = (request.POST.get("node_id") or "").strip().lower()
    ok = lab.try_node_access(LOG, node_id, request.POST.get("node_password", ""), stats)
    NODE_ACCESS.labels(
        node=node_id or "unknown",
        result="granted" if ok else "denied",
    ).inc()
""",
    )
    add_body(
        doc,
        "После общей авторизации пользователь отдельно подтверждает доступ к "
        "конкретному узлу. Метрика NODE_ACCESS фиксирует успешные и неуспешные "
        "обращения к alpha, beta и gamma.",
    )

    add_heading(doc, "3.2 Файл tasks/student_auth.py", 2)
    add_heading(doc, "Блок 1. Проверка включения Supabase", 3)
    add_code(
        doc,
        """
# Блок проверки облачной авторизации
def supabase_enabled() -> bool:
    return bool(os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_SERVICE_KEY"))
""",
    )
    add_body(doc, "Если SUPABASE_URL и SUPABASE_SERVICE_KEY заданы, приложение использует облачную таблицу students.")

    add_heading(doc, "Блок 2. REST-запрос к таблице students", 3)
    add_code(
        doc,
        """
# Блок запроса к Supabase
query = urllib.parse.urlencode(
    {
        "login": f"eq.{login}",
        "access_key": f"eq.{access_key}",
        "role": f"eq.{role}",
        "active": "eq.true",
        "select": "login,password,access_key,role,fio",
    }
)
url = f"{base}/rest/v1/{_table()}?{query}"
""",
    )
    add_body(
        doc,
        "Запрос фильтрует запись не только по логину, но и по суперключу, роли "
        "и активности. Это позволяет реализовать сценарий ежедневного обновления "
        "ключа доступа.",
    )

    add_heading(doc, "3.3 Файл tasks/audit.py", 2)
    add_heading(doc, "Блок 1. Определение IP-адреса клиента", 3)
    add_code(
        doc,
        """
# Блок получения IP-адреса
def client_ip(request: HttpRequest) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip() or None
    remote = request.META.get("REMOTE_ADDR")
    return remote or None
""",
    )
    add_body(
        doc,
        "IP-адрес сохраняется в журнале аудита. В целевой вузовской версии "
        "этот блок может быть расширен до allow-list проверки диапазонов сети вуза.",
    )

    add_heading(doc, "Блок 2. Запись локального и облачного аудита", 3)
    add_code(
        doc,
        """
# Блок записи в SQLite
AccessAuditLog.objects.create(
    event_type=event_type,
    login=login[:128],
    role=role[:16],
    node=node[:32],
    ip_address=ip,
    user_agent=ua,
    detail=detail[:512],
)

# Блок записи в Supabase access_audit
payload_full = {
    "event_type": event_type,
    "login": login[:128],
    "role": role[:16],
    "node": node[:32],
    "ip_address": (ip or "")[:64],
    "detail": detail[:512],
    "success": not event_type.endswith("fail"),
}
""",
    )
    add_body(
        doc,
        "Локальный аудит нужен для автономной работы и резервирования, а "
        "Supabase-аудит нужен для централизованного анализа событий безопасности.",
    )

    add_heading(doc, "3.4 Файл tasks/security_middleware.py", 2)
    add_heading(doc, "Блок 1. Проверка неактивности", 3)
    add_code(
        doc,
        """
# Блок контроля времени сессии
if now - last > idle_limit:
    expired_reason = "idle"
elif absolute_limit > 0 and now - login_at > absolute_limit:
    expired_reason = "absolute"
""",
    )
    add_body(
        doc,
        "Если студент оставил открытую сессию без активности, приложение "
        "завершает доступ. Это снижает риск запуска посторонних задач через "
        "оставленную вкладку.",
    )

    add_heading(doc, "3.5 Файл tasks/metrics.py", 2)
    add_heading(doc, "Блок 1. Метрики безопасности", 3)
    add_code(
        doc,
        """
# Блок метрик безопасности
LOGIN_ATTEMPTS = Counter("cluster_login_attempts_total", "Попытки входа", ["result"])
NODE_ACCESS = Counter("cluster_node_access_attempts_total", "Доступ к узлам", ["node", "result"])
DENY_REASONS = Counter("cluster_access_denied_total", "Отказы доступа", ["reason"])
""",
    )
    add_body(
        doc,
        "Эти метрики собираются Prometheus и визуализируются в Grafana. Они "
        "показывают входы, отказы и обращения к узлам кластера.",
    )


def add_config_analysis(doc: Document) -> None:
    doc.add_page_break()
    add_heading(doc, "4. Разбор конфигурационных файлов .replit и replit.nix", 1)
    add_body(
        doc,
        "В соответствии с заданием конфигурационные файлы также разобраны на "
        "функциональные части. Эти файлы описывают запуск проекта в среде Replit "
        "и состав системного окружения.",
    )

    add_heading(doc, "4.1 Файл .replit", 2)
    add_code(
        doc,
        """
# Блок выбора модулей среды
modules = ["python-3.12", "web", "bash"]
""",
    )
    add_body(doc, "Подключаются Python, web-модуль и bash, необходимые для запуска Django и shell-скриптов.")

    add_code(
        doc,
        """
# Блок команды запуска
run = "bash scripts/deploy_replit.sh"
""",
    )
    add_body(doc, "Команда запуска делегирована в deploy_replit.sh, чтобы подготовка окружения и старт Django были вынесены в отдельный скрипт.")

    add_code(
        doc,
        """
# Блок Nix-канала
[nix]
channel = "stable-25_05"
""",
    )
    add_body(doc, "Используется стабильный канал Nix, из которого Replit берёт системные пакеты.")

    add_code(
        doc,
        """
# Блок workflow
[workflows]
runButton = "Project"

[[workflows.workflow]]
name = "Project"
mode = "parallel"

[[workflows.workflow.tasks]]
task = "shell.exec"
args = "bash scripts/deploy_replit.sh"
waitForPort = 8000
""",
    )
    add_body(doc, "Workflow описывает поведение кнопки Run и ожидание открытия порта 8000.")

    add_code(
        doc,
        """
# Блок проброса портов
[[ports]]
localPort = 8000
externalPort = 80
""",
    )
    add_body(doc, "Django работает на локальном порту 8000, а Replit публикует его как внешний web-порт 80.")

    add_heading(doc, "4.2 Файл replit.nix", 2)
    add_code(
        doc,
        """
# Блок системного окружения Nix
{ pkgs }:
{
  deps = [
    pkgs.python312
    pkgs.python312Packages.pip
    pkgs.nodejs_20
    pkgs.bash
  ];
}
""",
    )
    add_body(
        doc,
        "Файл replit.nix задаёт системные зависимости. Python нужен для Django, "
        "pip — для установки Python-пакетов, Node.js — для сборки frontend/Vite, "
        "bash — для запуска shell-скриптов. Таким образом, .replit отвечает за "
        "сценарий запуска, а replit.nix — за состав окружения.",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = setup_document()
    title_page(doc)
    add_project_structure(doc)
    add_code_analysis(doc)
    add_config_analysis(doc)
    doc.save(OUT_DOCX)
    print(OUT_DOCX)


if __name__ == "__main__":
    main()
