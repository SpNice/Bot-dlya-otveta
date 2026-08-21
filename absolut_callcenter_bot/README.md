# Absolut Callcenter Bot

Telegram-бот для кол-центра компании «Абсолют». Отвечает клиентам как
сотрудник: определяет тип запроса (прайс, наличие, доставка, реквизиты,
жалоба, статус заказа, заявка на дилерство) и отвечает на языке клиента.

## Как это работает

1. Клиент пишет боту в Telegram, часто несколькими короткими сообщениями подряд.
2. `buffer.py` склеивает эти сообщения — обработка запускается только когда
   клиент "замолчал" на 4 секунды (`DEBOUNCE_SECONDS` в buffer.py).
3. `intent.py` через Claude определяет тип запроса и язык клиента.
4. `router.py` направляет в нужную ветку логики.
5. `reply.py` формирует ответ клиенту на его языке.
6. Жалобы и заявки на дилерство дополнительно уходят менеджеру
   (`MANAGER_CHAT_ID`) — бот их не решает сам.

## Установка

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# заполните .env: TELEGRAM_TOKEN, ANTHROPIC_API_KEY, MANAGER_CHAT_ID
```

Положите реальные файлы в `files/`:
- `catalog.pdf`
- `requisites.pdf`

Прайс-лист отправляется не файлом, а ссылкой — готовое сообщение с
эмодзи на трёх языках лежит в `templates.py` (`PRICE_LIST_URL` в
`config.py` задаёт саму ссылку).

## Наполнение данных (остатки, заказы)

При первом запуске создаются пустые таблицы `stock` и `orders` в SQLite
(`callcenter.db`). Заполните их своими данными, например:

```python
import sqlite3
conn = sqlite3.connect("callcenter.db")
conn.execute("INSERT INTO stock (product, quantity) VALUES (?, ?)", ("Товар А", 120))
conn.execute("INSERT INTO orders (order_id, status) VALUES (?, ?)", ("1001", "в пути"))
conn.commit()
```

Либо подключите вместо SQLite вашу реальную БД/таблицу — правьте только
`storage.py`, остальной код не завязан на конкретное хранилище.

## Запуск локально

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Для локального теста с реальным Telegram нужен публичный HTTPS-адрес
(например через `ngrok http 8000`).

## Деплой на Railway

1. Загрузите проект в свой репозиторий на GitHub (создайте новый репозиторий и запушьте эти файлы).
2. Зайдите на [railway.app](https://railway.app), войдите через GitHub.
3. New Project → Deploy from GitHub repo → выберите репозиторий с этим проектом.
4. Railway сам определит Python-проект по `requirements.txt` и `Procfile`/`railway.json` и запустит `uvicorn main:app`.
5. В разделе **Variables** добавьте переменные окружения (те же, что в `.env.example`):
   - `TELEGRAM_TOKEN`
   - `ANTHROPIC_API_KEY`
   - `MANAGER_CHAT_ID`
   - `DB_PATH` (можно оставить `callcenter.db`)
6. После первого деплоя Railway выдаст публичный URL вида `https://ваш-проект.up.railway.app` (Settings → Networking → Generate Domain, если не сгенерирован автоматически).
7. Зарегистрируйте webhook — локально или через встроенный терминал Railway:
   ```bash
   python set_webhook.py https://ваш-проект.up.railway.app/webhook
   ```

**Важно про хранение данных:** файловая система на Railway не гарантированно постоянна между редеплоями — при каждом новом деплое `callcenter.db` (SQLite) может обнулиться. Для теста это не страшно, но для продакшена подключите Railway Postgres (Add plugin → Database → PostgreSQL) и перепишите `storage.py` под него, либо держите SQLite-файл на подключённом Volume (Settings → Volumes).

## Структура проекта

```
config.py          — переменные окружения, пути к файлам, клиент Anthropic
buffer.py           — склейка сообщений клиента (debounce)
intent.py            — классификация типа запроса и языка через Claude
reply.py              — генерация ответа клиенту на его языке
templates.py            — готовое сообщение с прайс-листом (ru/uz/en)
telegram_api.py           — отправка сообщений/файлов в Telegram
storage.py               — SQLite: история, лиды, остатки, заказы
router.py                 — распределение по веткам логики
main.py                    — FastAPI webhook
set_webhook.py              — регистрация webhook в Telegram
Procfile                      — команда запуска для Railway
railway.json                    — конфиг Railway (healthcheck, рестарт)
.gitignore                        — исключает .env, venv, БД из git
```

## Что стоит доделать под продакшен

- Заменить SQLite на вашу реальную БД, если данные об остатках/заказах
  уже где-то ведутся (правится только `storage.py`)
- Логирование ошибок в отдельный канал/чат для мониторинга
- Rate-limiting на webhook, если ожидается высокая нагрузка
