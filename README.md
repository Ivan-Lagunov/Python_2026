# Домашнее задание 2 — Python

Решение задач A, B и C.

## Структура
- `notebooks/Задача_A.ipynb` — статистический анализ учебных данных и кластеризация.
- `notebooks/Задача_В.ipynb` — очистка транзакций, визуализация, регрессия и прогноз.
- `backend/` — FastAPI, SQLAlchemy, аутентификация и фоновые задачи.
- `data/` — исходные CSV-файлы из задания.

## Запуск аналитики
Установить зависимости:
```bash
pip install pandas numpy matplotlib seaborn scikit-learn jupyter
```
Открыть ноутбуки из папки `notebooks` и выполнить ячейки сверху вниз.

## Запуск backend через Docker
Из корня проекта:
```bash
docker compose up --build
```
Swagger UI: http://localhost:8000/docs

Тестовые учётные записи:
- `student` / `student123`
- `demo` / `demo123`

Клиент запускается на хосте:
```bash
pip install requests
python backend/client.py
```
При запросе URL указать `http://localhost:8000`.

## API
- `POST /auth/login` — получить bearer-токен.
- `GET /tasks/types` — доступные типы задач.
- `POST /tasks` — запустить задачу (`busy` или `primes`).
- `GET /tasks` — список собственных запусков.
- `GET /tasks/{id}` — статус, результат, файл или ошибка.

Пример запуска:
```json
{"task_type":"busy","params":{"seconds":8}}
```
или
```json
{"task_type":"primes","params":{"limit":1000000}}
```
