import logging
from fastapi import FastAPI, Request

from buffer import add_message
from router import handle_message
from storage import init_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Absolut Callcenter Bot")


@app.on_event("startup")
async def on_startup():
    init_db()
    logger.info("База данных инициализирована")


@app.get("/")
async def health_check():
    return {"status": "ok"}


@app.post("/webhook")
async def telegram_webhook(request: Request):
    update = await request.json()
    message = update.get("message")

    if not message or "text" not in message:
        return {"ok": True}

    chat_id = message["chat"]["id"]
    text = message["text"]

    await add_message(chat_id, text, on_ready=handle_message)
    return {"ok": True}
