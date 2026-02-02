# atly

REST API «Добавление товара в заказ»

> ⚠️ MVP. Проект реализован в рамках тестового задания.

## Запуск проекта

### 1. Клонирование

``` bash
git clone https://github.com/sibeardev/atly.git
cd atly
```

### 2. Создайте файл окружения `.env`

```plaintext
POSTGRES__USER={user}
POSTGRES__PASSWORD={yourpassword}
POSTGRES__DB={catalog_db}
```

### 3. Настройка Alembic

В `alembic.ini` найдите `sqlalchemy.url` и установите:

```ini
sqlalchemy.url = postgresql+asyncpg://user:yourpassword@db:5432/db
```

user, yourpassword и db должны совпадать с настройками из `.env`

### 4. Запуск через Docker

``` bash
docker-compose up --build
```

### 5. Применение миграций

``` bash
docker compose exec api uv run alembic upgrade head
```

После запуска сервисы доступны по следующим адресам:

- Swagger UI: <http://localhost:8000/docs>
- Redoc: <http://localhost:8000/redoc>

### 6. Заполнение тестовыми данными

Данные загружаются из `data/test_data.json`:

``` bash
docker compose exec api uv run python -m scripts.seed
```

### 7. SQL запросы

- Получение информации о сумме товаров заказанных под каждого клиента (Наименование клиента, сумма)

``` bash
docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" < /sql/customer_order_totals.sql'
```

- Найти количество дочерних элементов первого уровня вложенности для категорий номенклатуры.

``` bash
docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" < /sql/category_children_count.sql'
```

- Написать текст запроса для отчета (view) «Топ-5 самых покупаемых товаров за последний месяц» (по количеству штук в заказах).

``` bash
docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" < /sql/view_top5_products_last_month.sql'
```

``` bash
docker compose exec -T db sh -c \
  'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "SELECT * FROM view_top5_products_last_month;"'
```

### 8. Остановить приложение и БД

Ctrl+C или

```bash
docker compose down
```
