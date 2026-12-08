# Домашнее задание 5: Web UI автотесты (UI Testing Playground)

Модульный проект web-автотестов для сайта [UI Testing Playground](http://www.uitestingplayground.com/home) с применением паттернов проектирования и отчётностью Allure.

## Стек

- Python 3.11+
- `playwright` &mdash; автоматизация браузера Chromium с автоожиданиями и перехватом нативных диалогов
- `pytest` &mdash; запуск, фикстуры, хуки и параметризация тестов
- `allure-pytest` &mdash; шаги (`@allure.step`), вложения скриншотов страниц и генерация HTML-отчёта

## Применённые паттерны проектирования

- **Page Object Model (POM) + BasePage** (`pages/base_page.py`, `pages/*_page.py`) &mdash; локаторы и действия с интерфейсом инкапсулированы в классах страниц; общая логика навигации, перезагрузки и снятия скриншотов вынесена в `BasePage`.
- **Page Component (Composite)** (`components/navbar.py`, `components/dynamic_table.py`) &mdash; переиспользуемые составные блоки страницы: общая навигационная панель `NavbarComponent` (подключена в `BasePage`) и WAI-ARIA таблица `DynamicTableComponent`, устойчивая к перестановке колонок и строк.
- **Page Factory / Page Registry** (`pages/page_factory.py`) &mdash; единая точка создания и открытия Page Object'ов по имени или через типизированные фабричные методы.
- **Fluent Interface** &mdash; методы страниц возвращают `self` (`pages.sample_app().open().login(credentials)`) или следующий Page Object при навигации (`pages.home().open().open_dynamic_table()`).
- **Value Object / Test Data** (`data/models.py`, `data/test_data.py`) &mdash; неизменяемые датаклассы (`Credentials`, `DialogRecord`, `ConfirmScenario`, `PromptScenario`) и отдельные таблицы параметризации.
- **Configuration** (`config/settings.py`) &mdash; централизованные настройки запуска через переменные окружения (`BASE_URL`, `BROWSER_NAME`, `HEADLESS`, `TIMEOUT_MS`, `BROWSER_EXECUTABLE`).
- **Lifecycle Hooks** (`tests/conftest.py`) &mdash; изолированный `BrowserContext` на каждый тест и автоматическое прикрепление скриншота в Allure при падении теста (`pytest_runtest_makereport`).

## Структура проекта

```text
hw5/
├── config/
│   └── settings.py                # Конфигурация (BASE_URL, HEADLESS, TIMEOUT_MS и др.)
├── components/
│   ├── base_component.py          # Базовый класс Page Component
│   ├── navbar.py                  # Компонент верхней панели навигации (UITAP / Home / Resources)
│   └── dynamic_table.py           # Компонент WAI-ARIA таблицы (устойчив к перемешиванию DOM)
├── pages/
│   ├── base_page.py               # Базовый Page Object + вложения скриншотов в Allure
│   ├── home_page.py               # Главная страница /home и переходы к задачам
│   ├── sample_app_page.py         # Задача 1: /sampleapp (устойчивые локаторы при динамических id)
│   ├── dynamic_table_page.py      # Задача 2: /dynamictable
│   ├── alerts_page.py             # Задача 3: /alerts (alert / confirm / prompt + отложенный alert)
│   └── page_factory.py            # Page Factory / Registry
├── data/
│   ├── models.py                  # Value Objects (Credentials, DialogRecord, сценарии)
│   └── test_data.py               # Параметризованные тестовые наборы
├── tests/
│   ├── conftest.py                # Фикстуры Playwright, PageFactory, хук скриншота при ошибке
│   ├── test_sample_app.py         # 10 тестов для Sample App
│   ├── test_dynamic_table.py      # 3 теста для Dynamic Table
│   └── test_alerts.py             # 7 тестов для Alerts
├── screenshots/
│   ├── allure-overview.png        # Скриншот обзорной страницы отчёта Allure
│   └── allure-suites.png          # Скриншот пройденных сьютов с шагами и вложениями
├── pyproject.toml
└── requirements.txt
```

## Выбранные задачи и покрытие (20 тестов)

1. **Sample App (`/sampleapp`)** &mdash; 10 тестов:
   - переход с главной `/home`, проверка начального состояния и навигации;
   - успешный вход с паролем `pwd` для разных форматов имени (включая пробелы и цифры), проверка текста `Welcome, <user>!`, CSS-класса `text-success` и смены кнопки на `Log Out`;
   - выход (`Log Out`) с возвратом в `User logged out.` и очисткой полей;
   - 5 негативных кейсов (неверный пароль, пустой пароль, пустой логин, оба поля пустые, неверный регистр пароля `PWD`) с проверкой `Invalid username/password` и `text-danger`;
   - локаторы завязаны на `name="UserName"` / `name="Password"`, так как `id` полей генерируются случайно через `guid()` при загрузке.
2. **Dynamic Table (`/dynamictable`)** &mdash; 3 теста:
   - переход с `/home`, извлечение CPU процесса `Chrome` из WAI-ARIA таблицы независимо от порядка колонок и строк и сверка с жёлтым индикатором `p.bg-warning`;
   - проверка устойчивости при 3 последовательных перезагрузках страницы с перемешиванием DOM;
   - проверка целостности структуры таблицы (все 5 колонок, все 4 процесса, формат процентов CPU).
3. **Alerts (`/alerts`)** &mdash; 7 тестов:
   - переход с `/home`, проверка нативного `alert`;
   - проверка `confirm` для обоих исходов (`OK -> Yes`, `Cancel -> No`), включая перехват отложенного второго `alert` без `time.sleep`;
   - проверка `prompt` для пользовательского значения (`dogs -> User value: dogs`), значения по умолчанию (`cats`) и отмены (`no answer`);
   - сквозной проход всего сценария со страницы (`Alert -> Confirm OK -> Prompt "dogs"`).

## Как запустить

### 1. Подготовить окружение и установить браузер

Из директории `hw5`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

### 2. Запустить автотесты

Обычный запуск (в headless-режиме):

```bash
pytest
```

Запуск с сохранением результатов для Allure:

```bash
pytest --alluredir=allure-results --clean-alluredir
```

Запуск с видимым окном браузера или другим базовым URL:

```bash
HEADLESS=false BASE_URL=http://www.uitestingplayground.com pytest --alluredir=allure-results --clean-alluredir
```

### 3. Сформировать и открыть отчёт Allure

```bash
allure serve allure-results
```

Или сгенерировать статический HTML-отчёт:

```bash
allure generate allure-results --clean -o allure-report
allure open allure-report
```

## Отчёт Allure

### Обзор прогона (20 / 20 passed)

![Allure Overview](screenshots/allure-overview.png)

### Сьюты, шаги и вложения

![Allure Suites](screenshots/allure-suites.png)
