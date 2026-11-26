# SSH Auth Log Dataset Pipeline

A small data preparation pipeline for SSH authentication logs. It profiles a raw export, cleans it, and builds an hourly dataset of failed and successful login attempts per source IP. The output is the input for brute-force detection and anomaly detection work.

Невеликий пайплайн підготовки даних для логів автентифікації SSH. Він перевіряє якість сирого експорту, очищує його та будує погодинний датасет невдалих і успішних спроб входу для кожної вихідної IP-адреси. Результат є вхідними даними для виявлення підбору пароля та аналізу аномалій.

> Learning project, part of a SOC and AI security study plan.
> Навчальний проєкт, частина плану з SOC та AI-безпеки.

---

## English

### Pipeline

| Step | Script | Input | Output |
|---|---|---|---|
| 1. Profile | `profile.py` | `data/auth_export.csv` | Quality report printed to console |
| 2. Clean | `clean.py` | `data/auth_export.csv` | `data/auth_cleaned.csv`, `data/rejected_auth_rows.csv` |
| 3. Aggregate | `aggregate.py` | `data/auth_cleaned.csv` | `data/dataset_hourly.csv` |

`run_pipeline.py` runs the three steps in order and stops at the first failure.

### Input format

A CSV file with these columns:

```text
timestamp,src_ip,user,status,port
```

Example rows:

```text
2026-11-10 10:00:01,203.0.113.5,root,failed,52744
10/11/2026 10:00:05,203.0.113.5,admin,Failed,52745
2026-11-10 10:01:12,198.51.100.7,alice,accepted,50112
```

### Cleaning rules

- Status values are stripped of whitespace and lowercased, so `Failed`, `failed`, and ` FAILED ` are the same.
- Timestamps in mixed formats are parsed and converted to UTC.
- Exact duplicate rows are removed.
- Rows with an unparseable timestamp, a missing IP, or a status other than `failed` or `accepted` are rejected. Each rejected row keeps a `reason` column, so nothing is dropped silently.

### Output: `dataset_hourly.csv`

One row per hour, source IP, and status:

| Column | Meaning |
|---|---|
| `hour` | Timestamp floored to the hour, UTC |
| `src_ip` | Source IP address |
| `status` | `failed` or `accepted` |
| `event_count` | Events in that hour for that IP and status |
| `unique_users` | Distinct usernames attempted by that IP in that hour |

### Assumptions

- Slash-separated dates (`10/11/2026`) are read day first. This must be verified against the source system.
- Timestamps without a timezone are treated as UTC. If the source logs local time, convert it explicitly before running the pipeline.

### Requirements

- Python 3.10 or newer
- pandas 2.0 or newer
- pytest 8.0 or newer (for tests)

### Installation

```bash
git clone https://github.com/<your-username>/ssh-auth-dataset.git
cd ssh-auth-dataset
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
python -m pip install -r requirements.txt
```

### Usage

Place your raw export at `data/auth_export.csv`, then run:

```bash
python run_pipeline.py
```

Run the tests:

```bash
python -m pytest -v
```

### Project structure

```text
ssh-auth-dataset/
├── data/                      # generated and input files (not committed, except samples)
├── tests/
│   └── test_clean.py          # tests for the cleaning logic
├── profile.py                 # quality report on raw data
├── clean.py                   # normalization, validation, rejection
├── aggregate.py               # hourly aggregation
├── run_pipeline.py            # runs the steps in order
├── requirements.txt
└── README.md
```

### Limitations

- The included data is synthetic. Real logs may contain formats not covered by the tests.
- The pipeline prepares data only. It does not yet detect attacks or train a model.
- Rejected rows are saved with a reason, but the reasons are not analyzed further.
- Timezone and day/month assumptions must be checked against each new data source.

### Roadmap

- Add a profile output file so the runner can check it too.
- Flag IPs that exceed a threshold of distinct usernames or failures per hour.
- Train a baseline anomaly model on the hourly dataset.

### Legal notice

Use this pipeline only on logs from systems you own or are authorized to analyze.

---

## Українська

### Пайплайн

| Крок | Скрипт | Вхід | Вихід |
|---|---|---|---|
| 1. Профілювання | `profile.py` | `data/auth_export.csv` | Звіт про якість даних у консолі |
| 2. Очищення | `clean.py` | `data/auth_export.csv` | `data/auth_cleaned.csv`, `data/rejected_auth_rows.csv` |
| 3. Агрегація | `aggregate.py` | `data/auth_cleaned.csv` | `data/dataset_hourly.csv` |

`run_pipeline.py` виконує три кроки по порядку і зупиняється на першій помилці.

### Формат вхідних даних

CSV-файл із цими колонками:

```text
timestamp,src_ip,user,status,port
```

Приклади рядків:

```text
2026-11-10 10:00:01,203.0.113.5,root,failed,52744
10/11/2026 10:00:05,203.0.113.5,admin,Failed,52745
2026-11-10 10:01:12,198.51.100.7,alice,accepted,50112
```

### Правила очищення

- Значення статусу очищуються від пробілів і приводяться до нижнього регістру, тож `Failed`, `failed` і ` FAILED ` вважаються однаковими.
- Мітки часу в різних форматах розбираються і переводяться в UTC.
- Точні дублікати рядків видаляються.
- Рядки з некоректною міткою часу, відсутньою IP-адресою або статусом, відмінним від `failed` чи `accepted`, відхиляються. Кожен відхилений рядок має колонку `reason`, тож нічого не зникає непомітно.

### Вихід: `dataset_hourly.csv`

Один рядок на кожну годину, вихідну IP-адресу і статус:

| Колонка | Значення |
|---|---|
| `hour` | Мітка часу, округлена до години, UTC |
| `src_ip` | Вихідна IP-адреса |
| `status` | `failed` або `accepted` |
| `event_count` | Кількість подій за годину для цієї IP і статусу |
| `unique_users` | Кількість різних імен користувачів, які IP намагалася використати за годину |

### Припущення

- Дати з косою рискою (`10/11/2026`) читаються як день-місяць. Це треба перевірити за джерелом.
- Мітки часу без часового поясу вважаються UTC. Якщо джерело веде журнал у локальному часі, перетворіть його явно перед запуском пайплайна.

### Вимоги

- Python 3.10 або новіший
- pandas 2.0 або новіший
- pytest 8.0 або новіший (для тестів)

### Встановлення

```bash
git clone https://github.com/<your-username>/ssh-auth-dataset.git
cd ssh-auth-dataset
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
python -m pip install -r requirements.txt
```

### Використання

Покладіть сирий експорт у `data/auth_export.csv` і запустіть:

```bash
python run_pipeline.py
```

Запуск тестів:

```bash
python -m pytest -v
```

### Структура проєкту

```text
ssh-auth-dataset/
├── data/                      # згенеровані та вхідні файли (не комітяться, крім зразків)
├── tests/
│   └── test_clean.py          # тести логіки очищення
├── profile.py                 # звіт про якість сирих даних
├── clean.py                   # нормалізація, перевірка, відхилення
├── aggregate.py               # погодинна агрегація
├── run_pipeline.py            # запускає кроки по порядку
├── requirements.txt
└── README.md
```

### Обмеження

- Дані, що входять до проєкту, синтетичні. Реальні логи можуть містити формати, яких немає в тестах.
- Пайплайн лише готує дані. Він поки що не виявляє атаки і не навчає модель.
- Відхилені рядки зберігаються з причиною, але причини далі не аналізуються.
- Припущення щодо часового поясу і порядку день-місяць треба перевіряти для кожного нового джерела даних.

### План розвитку

- Додати файл виводу профілювання, щоб раннер міг його перевіряти.
- Позначати IP, які перевищують поріг різних імен користувачів або невдалих спроб за годину.
- Навчити базову модель аномалій на погодинному датасеті.

### Застереження

Використовуйте цей пайплайн лише з логами систем, якими ви володієте або які маєте право аналізувати.