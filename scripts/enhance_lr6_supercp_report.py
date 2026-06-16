from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "docs" / "LR6_Батулин_КП-23-17"
MD_PATH = OUT_DIR / "ЛР6_Батулин_SUPERCP_ЕСПД.md"
DOCX_PATH = OUT_DIR / "ЛР6_Батулин_SUPERCP_ЕСПД.docx"


STRUCTURE_EXTRA = r"""

## 2.1 Детальная структура каталогов и файлов проекта

В соответствии с заданием была подробно рассмотрена структура папок проекта контейнера обеспечения безопасности. Проект имеет несколько контуров: прикладной контур Django, контур интерфейса, контур мониторинга, контур Supabase/SQL, контур документации и контур скриптов проверки.

### 2.1.1 Корневой каталог проекта

| Элемент | Тип | Содержание и назначение |
|---|---|---|
| `.env` | конфигурационный файл | Локальные секреты и параметры запуска: логины, пароли, ключи, Supabase, Prometheus, Grafana, сессии |
| `.env.example` | шаблон конфигурации | Пример переменных окружения без реальных значений секретов |
| `.replit` | конфигурация Replit | Описание модулей среды, команды запуска, workflow и проброса портов |
| `replit.nix` | конфигурация Nix/Replit | Список системных зависимостей: Python, pip, Node.js, bash |
| `manage.py` | управляющий файл Django | Запуск сервера, миграции, проверки Django |
| `main.py` | предметная логика | Проверка логина/пароля/суперключа и паролей вычислительных узлов |
| `db.sqlite3` | локальная БД | Сессии Django, миграции, локальный аудит |
| `requirements.txt` | зависимости Python | Django, prometheus_client, python-dotenv и другие пакеты |
| `pytest.ini` | конфигурация тестов | Параметры запуска pytest |
| `ARCHITECTURE_SCHEME_PROMPT.md` | архитектурное описание | Текст для генерации схемы контейнерного контура |

### 2.1.2 Каталог `cont_sc_site/`

Каталог `cont_sc_site/` является конфигурационным каталогом Django-проекта.

| Файл | Назначение |
|---|---|
| `settings.py` | Подключение приложений, middleware, БД SQLite, статических файлов, сессий, CSRF, security headers |
| `urls.py` | Главная маршрутизация: подключение `tasks.urls`, редирект старого `/access-control/` |
| `wsgi.py` | Точка входа WSGI |
| `asgi.py` | Точка входа ASGI |

### 2.1.3 Каталог `tasks/`

Каталог `tasks/` является основным Django-приложением контейнера безопасности.

| Файл/папка | Назначение |
|---|---|
| `views.py` | Центральная логика HTTP: вход, узлы, админка, API статуса, `/metrics`, CSRF failure |
| `student_auth.py` | Интеграция с Supabase `students`, fallback через `.env` |
| `audit.py` | Запись событий в SQLite и Supabase `access_audit` |
| `security_middleware.py` | Idle timeout, абсолютный срок сессии, security headers |
| `login_guard.py` | Ограничение попыток входа; в текущем стенде отключено через `LOGIN_MAX_ATTEMPTS=0` |
| `metrics.py` | Объявление Prometheus-метрик `cluster_*` |
| `node_servers.py` | Проверка реальных VPS-узлов при наличии `NODE_*_HOST` |
| `monitoring_status.py` | Проверка Prometheus, Grafana и Django `/metrics` |
| `models.py` | Модель локального аудита `AccessAuditLog` |
| `admin.py` | Регистрация аудита в Django Admin |
| `urls.py` | URL-адреса приложения: `/`, `/nodes/`, `/admin-panel/`, `/metrics` |
| `templates/tasks/` | HTML-шаблоны входа, узлов и админ-панели |
| `static/tasks/css/` | CSS пользовательского интерфейса и админ-панели |

### 2.1.4 Каталог `frontend/`

Каталог `frontend/` содержит Vite/React-сборку визуального фона Lightfall для главной страницы входа. Он используется только для генерации статического JS/CSS, которые затем попадают в `tasks/static/tasks/dist/`.

| Файл | Назначение |
|---|---|
| `package.json` | Node.js зависимости и команды сборки |
| `vite.config.js` | Конфигурация сборки Vite |
| `src/Lightfall.jsx` | React-компонент визуального эффекта |
| `src/login-entry.jsx` | Точка входа фронтенда |
| `src/Lightfall.css` | Стили визуального эффекта |

### 2.1.5 Каталог `lr11_monitoring/`

Каталог `lr11_monitoring/` содержит контейнерный мониторинговый контур.

| Файл/папка | Назначение |
|---|---|
| `docker-compose.yml` | Запуск `lr11-prometheus` и `lr11-grafana` |
| `prometheus/prometheus.yml` | Scrape-конфигурация Prometheus |
| `grafana/provisioning/datasources/prometheus.yml` | Автоподключение Prometheus datasource |
| `grafana/provisioning/dashboards/cluster_quality.json` | Дашборд качества и безопасности SUPERCP |
| `RUN_WINDOWS.txt` | Инструкция запуска мониторинга на Windows |

### 2.1.6 Каталог `scripts/`

Каталог `scripts/` содержит вспомогательные скрипты.

| Файл | Назначение |
|---|---|
| `check_monitoring.py` | Проверка связки Django → Prometheus → Grafana |
| `check_login_env.py` | Вывод текущих логинов/ключей из `.env` |
| `setup_monitoring.ps1` | Запуск мониторинга на Windows |
| `supabase_students.sql` | SQL для таблицы `students` |
| `generate_lr6_supercp_report.py` | Генерация документа ЛР6 и ЕСПД |
| `enhance_lr6_supercp_report.py` | Доформатирование документа под расширенный формат задания |

### 2.1.7 Каталог `screenshots_doklad/`

Каталог содержит материалы для доклада и презентации: Grafana, Prometheus targets, Supabase tables, главный экран входа, админ-панель, журнал аудита, экран узлов и архитектурную схему.
"""


CODE_EXTRA = r"""

## 4.7 Разбор кода на функциональные блоки с комментариями

В соответствии с заданием основные файлы проекта рассмотрены как набор функциональных блоков. Ниже приведён разбор с комментариями к наиболее важным строкам и методам. В документе блоки названы по выполняемому функционалу: блок конфигурации, блок ввода данных, блок проверки доступа, блок управления сессией, блок аудита, блок мониторинга.

### 4.7.1 `tasks/views.py` — основной файл веб-контейнера

```python
# Блок 1. Подключение библиотек и модулей проекта
import logging
import os
import time
from typing import Any

from django import get_version
from django.http import HttpRequest, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_GET

# Комментарий:
# здесь подключаются HTTP-типы Django, render/redirect для формирования ответа,
# а также get_version для отображения версии Django в админ-панели.

import main as lab

# Комментарий:
# main.py содержит предметную логику проверки логина, пароля,
# суперключа и паролей вычислительных узлов.

from .audit import log_access_event, recent_audit
from .login_guard import clear_login_attempts, is_login_locked, max_attempts, record_login_failure
from .metrics import DENY_REASONS, LOGIN_ATTEMPTS, NODE_ACCESS, NODE_REACHABLE, init_app_info, metrics_payload
from .monitoring_status import monitoring_snapshot
from .node_servers import probe_all_nodes
from .security_middleware import absolute_max_seconds, idle_timeout_seconds
from .student_auth import verify_student
```

```python
# Блок 2. Служебные функции статистики сессии
def _session_stats(request: HttpRequest) -> dict[str, Any]:
    raw_stats = request.session.get("stats")
    if isinstance(raw_stats, dict):
        return _plain_stats(raw_stats)
    return _plain_stats(lab.new_stats())

# Комментарий:
# функция получает статистику из серверной сессии Django.
# Если статистики ещё нет, создаётся новая структура через main.new_stats().
```

```python
# Блок 3. Блок контроля доступа по сессии и роли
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

# Комментарий:
# _require_login не допускает неавторизованного пользователя к защищённым страницам.
# _require_admin дополнительно проверяет роль администратора.
```

```python
# Блок 4. Блок аутентификации пользователя
def _authenticate(login: str, password: str, key: str, role: str, stats: dict[str, Any]) -> bool:
    rec = verify_student(login, password, key, role)
    if rec:
        stats["granted"] = int(stats.get("granted", 0)) + 1
        return True
    lab.try_access(LOG, login, password, key, stats)
    return False

# Комментарий:
# сначала используется Supabase/Student Auth;
# если запись не найдена, используется fallback-проверка в main.py.
```

```python
# Блок 5. Блок создания защищённой сессии
def _establish_session(request: HttpRequest, login: str, role: str) -> None:
    request.session.cycle_key()
    now = time.time()
    request.session["logged_in"] = True
    request.session["is_admin"] = role == "admin"
    request.session["user_login"] = login.strip()
    request.session["login_at"] = now
    request.session["last_activity"] = now
    request.session.modified = True
    clear_login_attempts(request)

# Комментарий:
# cycle_key() защищает от session fixation: после входа идентификатор сессии меняется.
# login_at и last_activity нужны для контроля срока жизни и неактивности.
```

```python
# Блок 6. Блок ввода данных через страницу входа
def index(request: HttpRequest) -> HttpResponse:
    if request.session.get("logged_in"):
        if request.session.get("is_admin"):
            return redirect("admin_panel")
        return redirect("nodes")

    if request.method == "POST":
        role = (request.POST.get("role") or "user").strip().lower()
        login = request.POST.get("login", "")
        password = request.POST.get("password", "")
        key = request.POST.get("key", "")

# Комментарий:
# при POST-запросе из формы извлекаются роль, логин, пароль и суперключ доступа.
# затем выполняется проверка и создаётся сессия.
```

```python
# Блок 7. Блок доступа к вычислительным узлам
def nodes(request: HttpRequest) -> HttpResponse:
    redir = _require_login(request)
    if redir:
        return redir
    if request.session.get("is_admin"):
        return redirect("admin_panel")

    if request.method == "POST":
        action = request.POST.get("action", "")
        if action == "node":
            node_id = (request.POST.get("node_id") or "").strip().lower()
            ok = lab.try_node_access(LOG, node_id, request.POST.get("node_password", ""), stats)

# Комментарий:
# обычный пользователь может работать с /nodes/.
# Администратор перенаправляется в admin-panel.
# Пароль конкретного узла проверяется через try_node_access().
```

```python
# Блок 8. Блок экспорта метрик
@require_GET
def metrics(request: HttpRequest) -> HttpResponse:
    body, content_type = metrics_payload()
    return HttpResponse(body, content_type=content_type)

# Комментарий:
# эндпоинт /metrics отдаёт данные в Prometheus text format.
# Prometheus опрашивает этот адрес каждые 15 секунд.
```

### 4.7.2 `tasks/student_auth.py` — блок облачной аутентификации

```python
# Блок 1. Проверка включения Supabase
def supabase_enabled() -> bool:
    return bool(os.environ.get("SUPABASE_URL") and os.environ.get("SUPABASE_SERVICE_KEY"))

# Комментарий:
# если URL проекта Supabase и service key заданы, приложение использует облачную таблицу students.
```

```python
# Блок 2. Формирование REST-запроса к таблице students
def lookup_supabase(login: str, access_key: str, role: str) -> StudentRecord | None:
    base = os.environ.get("SUPABASE_URL", "").rstrip("/")
    query = urllib.parse.urlencode({
        "login": f"eq.{login}",
        "access_key": f"eq.{access_key}",
        "role": f"eq.{role}",
        "active": "eq.true",
        "select": "login,password,access_key,role,fio",
    })
    url = f"{base}/rest/v1/{_table()}?{query}"

# Комментарий:
# поиск выполняется не только по логину, но и по суперключу и роли.
# Это позволяет моделировать ежедневную ротацию суперключа.
```

```python
# Блок 3. Итоговая проверка пользователя
def verify_student(login: str, password: str, access_key: str, role: str) -> StudentRecord | None:
    role = (role or "user").strip().lower()
    if role not in ("user", "admin"):
        return None
    rec = lookup_supabase(login, access_key, role)
    if rec is not None:
        if rec.password and rec.password != password:
            return None
        return rec

# Комментарий:
# роль user/admin строго проверяется.
# Даже если логин совпадает, запись с другой ролью не даст доступ.
```

### 4.7.3 `tasks/audit.py` — блок локального и облачного аудита

```python
# Блок 1. Определение IP-адреса клиента
def client_ip(request: HttpRequest) -> str | None:
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip() or None
    return request.META.get("REMOTE_ADDR") or None

# Комментарий:
# IP нужен для расследования инцидентов и для будущего ограничения доступа из сети вуза.
```

```python
# Блок 2. Запись события в локальную БД SQLite
AccessAuditLog.objects.create(
    event_type=event_type,
    login=login[:128],
    role=role[:16],
    node=node[:32],
    ip_address=ip,
    user_agent=ua,
    detail=detail[:512],
)

# Комментарий:
# локальный аудит сохраняется в таблице tasks_accessauditlog.
# Он нужен даже при временной недоступности Supabase.
```

```python
# Блок 3. Запись события в Supabase access_audit
url = f"{base}/rest/v1/{table}"
payload_full = {
    "event_type": event_type,
    "login": login[:128],
    "role": role[:16],
    "node": node[:32],
    "ip_address": (ip or "")[:64],
    "detail": detail[:512],
    "success": not event_type.endswith("fail") and event_type != "login_locked",
}

# Комментарий:
# облачный аудит позволяет показать централизованную фиксацию событий безопасности.
```

### 4.7.4 `tasks/security_middleware.py` — блок сессионной защиты

```python
# Блок 1. Параметры времени жизни сессии
def idle_timeout_seconds() -> int:
    return int(os.environ.get("SESSION_IDLE_TIMEOUT_SECONDS", "3600"))

def absolute_max_seconds() -> int:
    return int(os.environ.get("SESSION_ABSOLUTE_MAX_SECONDS", "43200"))

# Комментарий:
# idle timeout = 1 час без активности.
# absolute max = 12 часов с момента входа.
```

```python
# Блок 2. Проверка неактивности пользователя
if now - last > idle_limit:
    expired_reason = "idle"
elif absolute_limit > 0 and now - login_at > absolute_limit:
    expired_reason = "absolute"

# Комментарий:
# если студент оставил вкладку открытой, сессия будет завершена,
# что снижает риск несанкционированного доступа к вычислительным ресурсам.
```

### 4.7.5 `tasks/metrics.py` — блок мониторинга безопасности

```python
LOGIN_ATTEMPTS = Counter(
    "cluster_login_attempts_total",
    "Попытки входа в кластер",
    ["result"],
)

NODE_ACCESS = Counter(
    "cluster_node_access_attempts_total",
    "Попытки доступа к узлам кластера",
    ["node", "result"],
)

DENY_REASONS = Counter(
    "cluster_access_denied_total",
    "Отказы доступа по причинам",
    ["reason"],
)

# Комментарий:
# эти метрики используются в Grafana для демонстрации попыток входа,
# отказов доступа и обращений к узлам alpha/beta/gamma.
```

## 4.8 Разбор конфигурационных файлов `.replit` и `replit.nix`

### 4.8.1 Файл `.replit`

```toml
modules = ["python-3.12", "web", "bash"]
```

Комментарий: строка задаёт модули среды Replit. Для проекта требуются Python, web-среда и bash для запуска скриптов.

```toml
run = "bash scripts/deploy_replit.sh"
```

Комментарий: команда запуска проекта в Replit. Она делегирует запуск отдельному shell-скрипту, где можно подготовить окружение и запустить Django.

```toml
[nix]
channel = "stable-25_05"
```

Комментарий: выбирается стабильный канал Nix, из которого Replit получает системные пакеты.

```toml
[workflows]
runButton = "Project"

[[workflows.workflow]]
name = "Project"
mode = "parallel"
```

Комментарий: задаётся workflow для кнопки Run. Режим `parallel` позволяет запускать связанные задачи.

```toml
[[workflows.workflow.tasks]]
task = "shell.exec"
args = "bash scripts/deploy_replit.sh"
waitForPort = 8000
```

Комментарий: Replit запускает shell-команду и ждёт открытия порта 8000, на котором работает Django SUPERCP.

```toml
[[ports]]
localPort = 8000
externalPort = 80
```

Комментарий: локальный порт Django 8000 публикуется наружу как web-порт 80.

### 4.8.2 Файл `replit.nix`

```nix
{ pkgs }:
{
  deps = [
    pkgs.python312
    pkgs.python312Packages.pip
    pkgs.nodejs_20
    pkgs.bash
  ];
}
```

Комментарий:

- `pkgs.python312` — интерпретатор Python для Django-приложения;
- `pkgs.python312Packages.pip` — установка Python-зависимостей;
- `pkgs.nodejs_20` — сборка frontend/Vite Lightfall;
- `pkgs.bash` — выполнение shell-скриптов запуска.

Таким образом, `.replit` отвечает за сценарий запуска и проброс портов, а `replit.nix` — за состав системного окружения.
"""


def cover(title: str, code: str, gost: str, object_name: str = "SUPERCP Cluster Access Control") -> str:
    return f"""

УТВЕРЖДАЮ

«    » ____________ 2026 г.

Контейнер контроля доступа к вычислительным ресурсам SUPERCP
для защиты от угрозы использования суперкомпьютера паразитными процессами

{title}

{code}

Редакция 1.0

Документ разработан по {gost}

Объект документирования

{object_name}

2026

\\pagebreak
"""


COVERS = {
    "# ТЕХНИЧЕСКОЕ ЗАДАНИЕ": cover("ТЕХНИЧЕСКОЕ ЗАДАНИЕ", "КДВР.00001-01 33 01", "ГОСТ 19.201-78"),
    "# СПЕЦИФИКАЦИЯ": cover("СПЕЦИФИКАЦИЯ", "КДВР.00001-01 01 01", "ГОСТ 19.202-78"),
    "# ОПИСАНИЕ ПРОГРАММЫ": cover("ОПИСАНИЕ ПРОГРАММЫ", "КДВР.00001-01 13 01", "ГОСТ 19.402-78"),
    "# ПОЯСНИТЕЛЬНАЯ ЗАПИСКА": cover("ПОЯСНИТЕЛЬНАЯ ЗАПИСКА", "КДВР.00001-01 81 01", "ГОСТ 19.404-79"),
    "# ПРОГРАММА И МЕТОДИКА ИСПЫТАНИЙ": cover("ПРОГРАММА И МЕТОДИКА ИСПЫТАНИЙ", "КДВР.00001-01 51 01", "ГОСТ 19.301-79"),
    "# ВЕДОМОСТЬ ЭКСПЛУАТАЦИОННЫХ ДОКУМЕНТОВ": cover("ВЕДОМОСТЬ ЭКСПЛУАТАЦИОННЫХ ДОКУМЕНТОВ", "КДВР.00001-01 20 01", "ГОСТ 19.507-79"),
    "# ФОРМУЛЯР": cover("ФОРМУЛЯР", "КДВР.00001-01 30 01", "ГОСТ 19.501-78"),
    "# ОПИСАНИЕ ПРИМЕНЕНИЯ": cover("ОПИСАНИЕ ПРИМЕНЕНИЯ", "КДВР.00001-01 31 01", "ГОСТ 19.502-78"),
    "# РУКОВОДСТВО ОПЕРАТОРА": cover("РУКОВОДСТВО ОПЕРАТОРА", "КДВР.00001-01 34 01", "ГОСТ 19.505-79"),
    "# РУКОВОДСТВО СИСТЕМНОГО ПРОГРАММИСТА": cover("РУКОВОДСТВО СИСТЕМНОГО ПРОГРАММИСТА", "КДВР.00001-01 33 01", "ГОСТ 19.503-79"),
    "# РУКОВОДСТВО ПРОГРАММИСТА": cover("РУКОВОДСТВО ПРОГРАММИСТА", "КДВР.00001-01 32 01", "ГОСТ 19.504-79"),
}


def enhance_markdown(text: str) -> str:
    if "## 2.1 Детальная структура каталогов и файлов проекта" not in text:
        marker = "Таким образом, структура проекта обеспечивает реализацию функций контроля доступа, защиты сессий, локального и облачного аудита, мониторинга и визуализации состояния контейнера безопасности."
        text = text.replace(marker, marker + STRUCTURE_EXTRA)

    if "## 4.7 Разбор кода на функциональные блоки с комментариями" not in text:
        marker = "Метрики позволяют администратору увидеть рост отказов, подозрительные обращения к узлам и общую активность приложения."
        text = text.replace(marker, marker + CODE_EXTRA)

    if "Контейнер контроля доступа к вычислительным ресурсам SUPERCP\nдля защиты от угрозы использования суперкомпьютера паразитными процессами\n\nТЕХНИЧЕСКОЕ ЗАДАНИЕ" not in text:
        for heading, cover_text in COVERS.items():
            text = text.replace(heading, heading + cover_text, 1)
    return text


def add_table(doc: Document, line: str, rows: list[str]) -> None:
    headers = [cell.strip() for cell in line.strip("|").split("|")]
    body = []
    for row in rows:
        if set(row.replace("|", "").strip()) <= {"-", ":"}:
            continue
        body.append([cell.strip() for cell in row.strip("|").split("|")])
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        table.rows[0].cells[i].text = header
    for row in body:
        cells = table.add_row().cells
        for i, value in enumerate(row[: len(headers)]):
            cells[i].text = value


def save_docx(text: str) -> None:
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.8)
    section.right_margin = Inches(0.6)

    styles = doc.styles
    styles["Normal"].font.name = "Times New Roman"
    styles["Normal"].font.size = Pt(12)

    lines = text.splitlines()
    in_code = False
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        if stripped == r"\pagebreak":
            doc.add_page_break()
            i += 1
            continue

        if stripped.startswith("```"):
            in_code = not in_code
            i += 1
            continue

        if in_code:
            p = doc.add_paragraph(line)
            for run in p.runs:
                run.font.name = "Consolas"
                run.font.size = Pt(8)
            i += 1
            continue

        if stripped.startswith("![") and "](" in stripped and stripped.endswith(")"):
            caption = stripped[2 : stripped.find("]")]
            rel = stripped[stripped.find("(") + 1 : -1]
            img = ROOT / rel
            p = doc.add_paragraph(caption)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if img.exists():
                try:
                    doc.add_picture(str(img), width=Inches(6.1))
                    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
                except Exception:
                    doc.add_paragraph(f"[Изображение: {rel}]")
            i += 1
            continue

        if stripped.startswith("|") and "|" in stripped[1:]:
            rows = []
            j = i + 1
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows.append(lines[j])
                j += 1
            add_table(doc, stripped, rows)
            i = j
            continue

        if stripped.startswith("# "):
            p = doc.add_heading(stripped[2:], level=0)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif stripped.startswith("## "):
            doc.add_heading(stripped[3:], level=1)
        elif stripped.startswith("### "):
            doc.add_heading(stripped[4:], level=2)
        elif stripped.startswith("#### "):
            doc.add_heading(stripped[5:], level=3)
        elif stripped.startswith("- "):
            doc.add_paragraph(stripped[2:], style="List Bullet")
        elif len(stripped) > 2 and stripped[0].isdigit() and ". " in stripped[:5]:
            doc.add_paragraph(stripped[stripped.find(". ") + 2 :], style="List Number")
        elif stripped in {"УТВЕРЖДАЮ", "2026"} or stripped.startswith("КДВР.") or stripped.startswith("Редакция") or stripped.startswith("Документ разработан") or stripped.startswith("Объект документирования"):
            p = doc.add_paragraph(stripped)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif stripped:
            p = doc.add_paragraph(stripped)
            p.paragraph_format.first_line_indent = Inches(0.25)
        else:
            doc.add_paragraph("")
        i += 1

    try:
        doc.save(DOCX_PATH)
    except PermissionError:
        fallback = DOCX_PATH.with_name(DOCX_PATH.stem + "_v2.docx")
        doc.save(fallback)
        print(fallback)


def main() -> None:
    text = MD_PATH.read_text(encoding="utf-8")
    text = enhance_markdown(text)
    MD_PATH.write_text(text, encoding="utf-8")
    save_docx(text)
    print(MD_PATH)
    print(DOCX_PATH)


if __name__ == "__main__":
    main()
