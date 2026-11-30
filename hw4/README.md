# Домашнее задание 4: API-автотесты для Pizza Delivery

Модульный проект автотестов для REST API учебного приложения [NZRV-88/TestProject](https://github.com/NZRV-88/TestProject) (Pizza Delivery) с отчётностью Allure.

## Стек

- Python 3.11+
- `pytest` &mdash; запуск и параметризация тестов
- `httpx` &mdash; HTTP-клиент
- `pydantic` &mdash; строгая валидация структуры JSON-ответов (включая запрет лишних полей)
- `allure-pytest` &mdash; шаги запросов, вложения Request/Response JSON и генерация отчёта

## Структура проекта

```text
hw4/
├── config/
│   └── settings.py                  # Конфигурация (API_BASE_URL, API_TIMEOUT_SECONDS)
├── client/
│   └── api_client.py                # HTTP-клиент для /orders и /seminar/workflow/orders + Allure-шаги
├── models/
│   └── schemas.py                   # Pydantic-схемы ответов и ошибок (OrderResponse, ApiErrorResponse и др.)
├── data/
│   └── order_data.py                # Тестовые данные, билдеры payload и таблицы параметризации
├── tests/
│   ├── conftest.py                  # Фикстуры клиента и фабрики заказов
│   ├── test_create_order.py         # POST /orders: цены, зоны доставки, валидация
│   ├── test_get_and_list_orders.py  # GET /orders/{id}, GET /orders: получение, список, 400/404
│   ├── test_change_status.py        # PATCH /orders/{id}/status: жизненный цикл, переходы, 400/404/409
│   ├── test_cancel_and_remove_order.py # DELETE /orders/{id} и /remove: отмена, идемпотентность, удаление
│   └── test_seminar_workflow.py     # /seminar/workflow/orders: Event Storming workflow и board read model
├── screenshots/
│   ├── allure-overview.png          # Скриншот обзорной страницы отчёта Allure
│   └── allure-suites.png            # Скриншот списка пройденных сьютов в Allure
├── pyproject.toml
└── requirements.txt
```

## Покрытие тестами (59 кейсов)

- **Создание заказа (`POST /orders`)**: расчёт стоимости (`SMALL` 8.00 / `MEDIUM` 10.00 / `LARGE` 12.00 EUR, несколько позиций, регистронезависимый размер), определение зоны доставки (`CENTER` для `10*`/`11*`, `OUTSKIRTS` для остальных), опциональное поле `apartment`, заголовок `Location`, 11 негативных сценариев валидации (`400 Bad Request`).
- **Получение и список заказов (`GET /orders/{id}`, `GET /orders`)**: проверка полной и краткой структур ответа, `404 Not Found` для несуществующего UUID, `400 Bad Request` для некорректного UUID.
- **Смена статуса (`PATCH /orders/{id}/status`)**: полный цикл `CREATED -> PAID -> COOKING -> OUT_FOR_DELIVERY -> DELIVERED`, отмена из допустимых статусов, запрещённые переходы (`409 Conflict`), некорректные значения статуса и UUID (`400 Bad Request`), несуществующий заказ (`404 Not Found`).
- **Отмена и полное удаление (`DELETE /orders/{id}`, `DELETE /orders/{id}/remove`)**: сохранение причины отмены с обрезкой пробелов (`204 No Content`), идемпотентность повторной отмены с той же причиной, конфликт при другой причине и запрещённых статусах (`409 Conflict`), валидация `reason` (отсутствует, пустая, > 1000 символов &mdash; `400 Bad Request`), безвозвратное удаление и проверка исчезновения из `GET` и списка.
- **Seminar Workflow API (`/seminar/workflow/orders`)**: сквозной проход команд (`create -> payment-received -> start-cooking -> assign-courier -> deliver`) с проверкой `board` read model, негативные кейсы `400`/`404`.

## Как запустить

### 1. Запустить тестируемое приложение локально

Клонировать репозиторий и поднять backend с PostgreSQL через Docker Compose:

```bash
git clone https://github.com/NZRV-88/TestProject.git
cd TestProject
docker compose up -d --build db app
```

После запуска API доступно по адресу `http://localhost:8080` (Swagger UI: `http://localhost:8080/swagger-ui/index.html`).

### 2. Подготовить окружение и установить зависимости

Из директории `hw4`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Запустить автотесты

Обычный запуск:

```bash
pytest
```

Запуск с сохранением результатов для Allure:

```bash
pytest --alluredir=allure-results --clean-alluredir
```

При необходимости URL сервера и таймаут можно переопределить через переменные окружения:

```bash
API_BASE_URL=http://localhost:8080 API_TIMEOUT_SECONDS=10 pytest --alluredir=allure-results --clean-alluredir
```

### 4. Сформировать и открыть отчёт Allure

```bash
allure serve allure-results
```

Или сгенерировать статический HTML-отчёт:

```bash
allure generate allure-results --clean -o allure-report
allure open allure-report
```

## Отчёт Allure

### Обзор прогона (59 / 59 passed)

![Allure Overview](screenshots/allure-overview.png)

### Сьюты и детализация тестов

![Allure Suites](screenshots/allure-suites.png)
