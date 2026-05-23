from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt

BASE = Path(__file__).resolve().parent.parent
OUT_DIR = BASE / "docs" / "LR11"
OUT_FILE = OUT_DIR / "LR11_AVT_report_Batulin_detailed.docx"
SCREENS = OUT_DIR / "screens"
LR11_COPY = BASE / "lr11_monitoring" / "LR11_AVT_report_Batulin_detailed.docx"

STUDENT = "Батулин И.А."
GROUP = "КП-23-17"
PRODUCT = (
    "программное средство «Контроль доступа к вычислительному кластеру» "
    "(веб-приложение на Django, разработанное в рамках ЛР1–ЛР4 дисциплины АВТ)"
)


def style_doc(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(14)


def add_blocks(doc: Document, text: str) -> None:
    for block in text.strip().split("\n\n"):
        p = doc.add_paragraph(block.strip())
        p.paragraph_format.first_line_indent = Pt(28)
        p.paragraph_format.line_spacing = 1.15


def add_figure(doc: Document, path: Path, caption: str) -> None:
    if path.is_file():
        doc.add_picture(str(path), width=Inches(6.2))
        last = doc.paragraphs[-1]
        last.alignment = WD_ALIGN_PARAGRAPH.CENTER
    else:
        doc.add_paragraph(f"[Вставить рисунок: {path.name}]")
    cap = doc.add_paragraph(caption)
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(12)


def add_table_monitoring(doc: Document) -> None:
    doc.add_paragraph("Таблица 1 — Сравнительный анализ систем мониторинга для оценки качества")
    rows = [
        (
            "1",
            "Prometheus",
            "Сбор и хранение временных рядов, язык запросов PromQL, правила оповещения, "
            "service discovery, интеграция с Kubernetes и микросервисами. Подходит для "
            "метрик инфраструктуры и приложений.",
            "Открытое ПО; затраты — серверы хранения и сопровождение. Нет лицензии на ядро.",
            "Горизонтальное масштабирование, federation, работа при отказе отдельных target. "
            "На практике — высокая устойчивость при корректной настройке.",
            "Минималистичный веб-UI; для визуализации обычно используют Grafana. "
            "Требует знания PromQL.",
        ),
        (
            "2",
            "Grafana",
            "Построение дашбордов, Explore, алертинг, множество источников данных (Prometheus, "
            "Loki, SQL и др.), роли и организации.",
            "OSS + платные Cloud/Enterprise. Для учебного проекта — бесплатно.",
            "Зрелая платформа; надёжность зависит от backend и БД Grafana.",
            "Удобная визуализация, шаблоны дашбордов, низкий порог входа для аналитика.",
        ),
        (
            "3",
            "Zabbix",
            "Мониторинг серверов, сетевого оборудования, агенты Zabbix, триггеры, отчёты, "
            "карты сетей.",
            "Open Source; платная поддержка и некоторые модули опционально.",
            "Доказанная надёжность в ЦОД; требует выделенного администрирования.",
            "Функциональный, но перегруженный интерфейс; выше порог обучения.",
        ),
        (
            "4",
            "Nagios",
            "Проверки доступности хостов и сервисов, плагины, эскалация оповещений.",
            "Nagios Core — бесплатно; Nagios XI — коммерческий.",
            "Стабильные проверки; архитектура устаревает относительно cloud-native стека.",
            "Конфигурация через файлы; ограниченная современная визуализация.",
        ),
        (
            "5",
            "ELK Stack (Elastic)",
            "Сбор и анализ логов, поиск, Kibana, APM для трассировки.",
            "Basic — бесплатно; расширенные функции — подписка Elastic.",
            "Масштабируемо; ресурсоёмко по RAM/диску.",
            "Kibana мощная; внедрение сложнее связки Prometheus+Grafana для метрик.",
        ),
        (
            "6",
            "Datadog",
            "SaaS-мониторинг: метрики, логи, APM, синтетические проверки, облачные интеграции.",
            "Подписка по хостам и объёму данных.",
            "Отказоустойчивость обеспечивается провайдером.",
            "Быстрый старт без своей инфраструктуры; зависимость от вендора и стоимости.",
        ),
    ]
    table = doc.add_table(rows=1, cols=6)
    table.style = "Table Grid"
    for i, h in enumerate(
        ["№", "Система", "Функциональность", "Стоимость", "Надёжность", "Удобство использования"]
    ):
        table.rows[0].cells[i].text = h
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = val
    doc.add_paragraph()
    add_blocks(
        doc,
        """
По итогам сравнения для реализации модели качества выбрана связка Grafana + Prometheus: "
        "Prometheus выполняет сбор метрик с эндпоинта /metrics Django-приложения, Grafana обеспечивает "
        "наглядную оценку показателей качества в режиме, близком к эксплуатации."
        """,
    )


def add_metrics_table(doc: Document) -> None:
    doc.add_paragraph("Таблица 2 — Соответствие метрик мониторинга характеристикам качества (ГОСТ Р ИСО/МЭК 25010)")
    rows = [
        ("cluster_login_attempts_total", "Число попыток входа (granted/denied)", "Безопасность, функциональная пригодность"),
        ("cluster_node_access_attempts_total", "Попытки доступа к узлам α, β, γ", "Безопасность, надёжность"),
        ("cluster_access_denied_total", "Отказы по причинам (login_failed, node_access_denied)", "Безопасность"),
        ("cluster_http_request_duration_seconds", "Время обработки HTTP-запросов", "Производительность"),
        ("cluster_http_requests_total", "Объём HTTP-трафика", "Эксплуатация, сопровождаемость"),
        ('up{job="cluster_access"}', "Доступность целевого приложения для scraper", "Надёжность"),
    ]
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    table.rows[0].cells[0].text = "Метрика Prometheus"
    table.rows[0].cells[1].text = "Смысл"
    table.rows[0].cells[2].text = "Характеристика качества"
    for r in rows:
        c = table.add_row().cells
        for i, v in enumerate(r):
            c[i].text = v


def main() -> None:
    # Графики для вставки
    import subprocess
    import sys

    charts_script = BASE / "scripts" / "generate_lr11_charts.py"
    try:
        subprocess.run([sys.executable, str(charts_script)], check=True, cwd=str(BASE))
    except Exception as e:
        print(f"Charts: {e} (нужен matplotlib в .venv)")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    style_doc(doc)

    # Титул
    t = doc.add_paragraph()
    t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = t.add_run(
        "Министерство науки и высшего образования РФ\n"
        "Учебное заведение _________________________\n\n"
        "ОТЧЁТ ПО ЛАБОРАТОРНОЙ РАБОТЕ №11\n\n"
        "Дисциплина: автоматизированные технологии\n"
        "Тема: Качество программного обеспечения\n\n"
        f"Выполнил: студент группы {GROUP}\n{STUDENT}\n\n"
        "Проверил: _________________________\n\n"
        "2026"
    )
    r.font.size = Pt(14)
    doc.add_page_break()

    doc.add_heading("1. Цель работы", level=1)
    add_blocks(
        doc,
        """
Получить навыки оценки качества программного обеспечения на примере контейнера для обеспечения "
безопасности и сопровождения приложения. В рамках работы необходимо рассмотреть процесс менеджмента "
качества по ГОСТ 12207, выполнить сравнительный анализ систем мониторинга, построить модель качества "
по ГОСТ Р ИСО/МЭК 25010 для программного средства варианта ЛР1 и реализовать наблюдение за показателями "
качества с помощью выбранной системы мониторинга (Grafana + Prometheus).
        """,
    )

    doc.add_heading("2. Формулировка задания", level=1)
    add_blocks(
        doc,
        f"""
Объект исследования — {PRODUCT}.

Задачи работы:
1) описать процесс менеджмента качества по ГОСТ 12207 (политики, стандарты, процедуры);
2) провести сравнительный анализ 5–6 систем мониторинга (таблица 1);
3) подготовить модель качества по ГОСТ Р ИСО/МЭК 25010;
4) в приложении — настройка мониторинга и демонстрация показателей качества на реальных метриках приложения.
        """,
    )

    doc.add_heading("3. Результаты выполнения задания", level=1)

    doc.add_heading("3.1. Оценка процесса менеджмента качества по ГОСТ 12207", level=2)
    add_blocks(
        doc,
        """
ГОСТ 12207 (ISO/IEC 12207) определяет процессы жизненного цикла программных средств. Для рассматриваемого "
веб-приложения актуальны следующие группы процессов.

Процессы соглашения: определение требований в ТЗ ЛР1 (вход по логину, паролю, ключу суперкомпьютера; "
выбор узла кластера; разграничение доступа).

Процессы проекта: планирование итераций (ЛР4 — развёртывание в Replit; ЛР11 — внедрение мониторинга), "
управление конфигурацией (Git, .env, requirements.txt).

Технические процессы: анализ и проектирование (Django apps tasks, access_control), реализация (main.py, views), "
верификация (pytest), эксплуатация (runserver / Docker).

Вспомогательные процессы: документирование (отчёты, README), обеспечение качества (метрики Prometheus), "
управление рисками (мониторинг отказов входа).

Политика качества (условная организация-разработчик): обеспечение конфиденциальности учётных данных, "
доступность сервиса не ниже согласованного уровня, протоколирование попыток доступа.

Стандарты: ГОСТ Р ИСО/МЭК 25010; внутренний стандарт кодирования Python/Django; использование переменных "
окружения для секретов (LAB_LOGIN, LAB_PASSWORD, SUPERCOMPUTER_ACCESS_KEY, NODE_PASSWORD_*).

Процедуры: code review перед merge; тестирование перед демонстрацией; регламент изменения .env; "
ежедневный просмотр дашбордов Grafana; реагирование на падение up{job="cluster_access"}.
        """,
    )

    doc.add_heading("3.2. Сравнительный анализ систем мониторинга", level=2)
    add_table_monitoring(doc)

    doc.add_heading("3.3. Модель качества по ГОСТ Р ИСО/МЭК 25010", level=2)

    doc.add_heading("3.3.1. Модель измерения качества программного средства", level=3)
    add_blocks(
        doc,
        """
Модель качества продукта включает характеристики: функциональную пригодность, производительность, "
совместимость, удобство использования, надёжность, безопасность, сопровождаемость, переносимость. "
Качество при использовании — эффективность, результативность, удовлетворённость, риск, покрытие контекста, "
гибкость. Измерение выполняется через показатели, связанные со свойствами, которые агрегируются в оценки "
характеристик.
        """,
    )

    doc.add_heading("3.3.2. Подходы к качеству", level=3)
    add_blocks(
        doc,
        """
Превентивный подход: проверка полей формы входа до обращения к логике main.try_access. "
Реактивный подход: логирование отказов (wrong_login, wrong_password, wrong_key) в lab.log. "
Метрический подход: экспорт счётчиков Prometheus и визуализация в Grafana для непрерывной оценки.
        """,
    )

    doc.add_heading("3.3.3. Факторы, влияющие на качество", level=3)
    add_blocks(
        doc,
        """
Квалификация разработчика; полнота ТЗ; корректность .env; стабильность инфраструктуры (WSL, Docker); "
нагрузка на узлы; качество данных (актуальность паролей узлов); своевременность миграций Django.
        """,
    )

    doc.add_heading("3.3.4. Модель жизненного цикла качества", level=3)
    add_blocks(
        doc,
        """
Планирование показателей → внедрение сбора метрик → эксплуатационный мониторинг → анализ отклонений → "
корректирующие действия (исправление конфигурации, кода, инфраструктуры) → повторная оценка.
        """,
    )

    doc.add_heading("3.3.5. Свойства программного средства", level=3)
    add_blocks(
        doc,
        """
Корректность аутентификации; целостность сессии; авторизация на уровне узлов alpha, beta, gamma; "
ведение статистики granted/denied; приемлемое время отклика HTTP; понятные сообщения пользователю.
        """,
    )

    doc.add_heading("3.3.6. Показатели внутреннего, внешнего качества и качества при использовании", level=3)
    add_blocks(
        doc,
        """
Внутреннее качество: покрытие тестами, сложность модулей, соответствие стилю кода. "
Внешнее качество: доля успешных входов, число отказов по причинам, latency HTTP. "
Качество при использовании: удовлетворённость оператора кластера, время восстановления после сбоя.
        """,
    )

    doc.add_heading("3.3.7. Взаимосвязь качества ПС и качества данных", level=3)
    add_blocks(
        doc,
        """
Учётные записи и ключи — данные предметной области. Некорректный LAB_PASSWORD в .env приводит к ложным "
отказам (снижение функциональной пригодности). Утечка секретов — снижение безопасности. Метрики "
cluster_access_denied_total позволяют отслеживать последствия проблем с данными.
        """,
    )

    add_metrics_table(doc)

    doc.add_heading("3.4. Приложение. Настройка модели реализации качества (Grafana + Prometheus)", level=2)
    add_blocks(
        doc,
        """
Практическая часть выполнена в среде WSL (Ubuntu) с Docker. Каталог проекта: supercp/lr11_monitoring.

Этапы настройки:
1. Запуск Django: bash lr11_monitoring/run_django_for_metrics.sh (виртуальное окружение .venv, порт 8000, .env с LAB_LOGIN=student).
2. Запуск мониторинга: docker compose up -d (контейнеры lr11-prometheus, lr11-grafana).
3. Настройка источника данных Grafana: Prometheus, URL http://prometheus:9090, Save & test — успешно.
4. Проверка targets Prometheus: job cluster_access → UP (endpoint /metrics на host.docker.internal:8000).
5. Генерация нагрузки: входы на http://127.0.0.1:8000 (успешные и неуспешные), доступ к узлам.
6. Визуализация: Grafana Explore и дашборд «Качество ПС — контроль доступа к кластеру».

Учётные данные тестирования: логин student, пароль lab123, ключ super-key-demo; узел alpha — node-alpha-1.

Интерпретация полученных графиков:
— рост sum(cluster_login_attempts_total) отражает активность пользователей и накопление попыток входа;
— метрика up{job="cluster_access"}=1 подтверждает доступность приложения; кратковременный провал до 0 "
        "зафиксирован при перезапуске сервера (fuser -k 8000/tcp), после чего сервис восстановлен.
        """,
    )

    figures = [
        (SCREENS / "fig01_grafana_datasource.png", "Рисунок 1 — Проверка источника данных Prometheus в Grafana"),
        (SCREENS / "fig02_prometheus_targets.png", "Рисунок 2 — Состояние targets Prometheus (cluster_access и prometheus — UP)"),
        (SCREENS / "fig03_login_attempts.png", "Рисунок 3 — Метрика sum(cluster_login_attempts_total): попытки входа (безопасность)"),
        (SCREENS / "fig04_availability_up.png", "Рисунок 4 — Метрика up{job=\"cluster_access\"}: доступность приложения (надёжность)"),
    ]
    for path, caption in figures:
        add_figure(doc, path, caption)

    add_blocks(
        doc,
        """
Примечание: при наличии собственных скриншотов из Grafana/Prometheus их можно заменить рисунки 1–4 "
        "в данном файле через Word (Вставка → Рисунок) без изменения текста отчёта.
        """,
    )

    doc.add_heading("4. Краткие выводы", level=1)
    add_blocks(
        doc,
        """
В ходе лабораторной работы №11 изучены подходы к менеджменту качества ПО по ГОСТ 12207 и модели "
ГОСТ Р ИСО/МЭК 25010. Выполнен сравнительный анализ шести систем мониторинга; для практики выбраны "
Grafana и Prometheus как оптимальное сочетание функциональности, стоимости (open source), надёжности и "
удобства визуализации.

Для программного средства контроля доступа к вычислительному кластеру реализован экспорт метрик на "
эндпоинте /metrics и настроен сбор в Prometheus. На дашборде Grafana подтверждена работоспособность "
показателей: попытки входа, доступность сервиса. Таким образом, цель работы достигнута: получены навыки "
оценки качества ПО с использованием современного контейнера мониторинга.
        """,
    )

    doc.add_heading("5. Список использованной литературы", level=1)
    for i, ref in enumerate(
        [
            "ГОСТ 12207-2010. Информационная технология. Системная и программная инженерия. Процессы жизненного цикла программных средств.",
            "ГОСТ Р ИСО/МЭК 25010-2015. Системная и программная инженерия. Модели качества систем и программного обеспечения.",
            "Prometheus Documentation. https://prometheus.io/docs/introduction/overview/",
            "Grafana Documentation. https://grafana.com/docs/grafana/latest/",
            "Материалы лекции по теме 11 «Качество программного обеспечения» (АВТ).",
            "Репозиторий проекта: https://github.com/IlyaBatulin/supercp (каталоги tasks/, lr11_monitoring/).",
        ],
        1,
    ):
        doc.add_paragraph(f"{i}. {ref}")

    doc.save(OUT_FILE)
    LR11_COPY.parent.mkdir(parents=True, exist_ok=True)
    doc.save(LR11_COPY)
    print(f"Saved: {OUT_FILE}")
    print(f"Copy:  {LR11_COPY}")


if __name__ == "__main__":
    main()
