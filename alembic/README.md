# Миграции базы данных (Alembic)

## Использование

### Инициализация (уже выполнено)
```bash
alembic init alembic
```

### Создание миграции
```bash
# Автоматическое создание миграции на основе изменений моделей
alembic revision --autogenerate -m "описание изменений"

# Ручное создание пустой миграции
alembic revision -m "описание изменений"
```

### Применение миграций
```bash
# Применить все миграции
alembic upgrade head

# Применить до конкретной ревизии
alembic upgrade <revision>

# Откатить на одну миграцию
alembic downgrade -1

# Откатить до конкретной ревизии
alembic downgrade <revision>
```

### Просмотр истории
```bash
# Текущая версия
alembic current

# История миграций
alembic history

# Показать SQL запросы без применения
alembic upgrade head --sql
```

## Структура

- `alembic/versions/` - файлы миграций
- `alembic/env.py` - конфигурация окружения
- `alembic.ini` - основные настройки Alembic
