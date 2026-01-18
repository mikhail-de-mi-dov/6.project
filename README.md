## 🚀 Установка и запуск

### Требования

- Docker и Docker Compose
- Python 3.11+

### Запуск через Docker Compose (рекомендуется)

```bash
cd 6.Project

docker-compose up -d

```

API будет доступен по адресу: http://localhost:8001

### Локальная установка

```bash
python -m venv venv
source venv/bin/activate

pip install -r requirements.txt

cp .env.example .env

uvicorn app.main:app --reload
```

## 📚 API Документация

После запуска приложения доступна интерактивная документация:

- **Swagger UI**: http://localhost:8001/docs
- **ReDoc**: http://localhost:8001/redoc



## 🧪 Тестирование

```bash
# Запуск
pytest

# С покрытием
pytest --cov=app --cov-report=html

# Только unit тесты
pytest tests/unit

# Только интеграционные тесты
pytest tests/integration
```
