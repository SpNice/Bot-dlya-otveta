import logging
import httpx
from config import TELEGRAM_TOKEN

logger = logging.getLogger(__name__)

BASE_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}"


async def send_message(chat_id: int | str, text: str):
    async with httpx.AsyncClient(timeout=15) as client:
        resp = await client.post(f"{BASE_URL}/sendMessage", json={
            "chat_id": chat_id,
            "text": text,
        })
        if resp.status_code != 200:
            logger.error("Telegram sendMessage error: %s", resp.text)


async def send_document(chat_id: int | str, file_path: str):
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            with open(file_path, "rb") as f:
                resp = await client.post(
                    f"{BASE_URL}/sendDocument",
                    data={"chat_id": chat_id},
                    files={"document": f},
                )
            if resp.status_code != 200:
                logger.error("Telegram sendDocument error: %s", resp.text)
    except FileNotFoundError:
        logger.error("Файл не найден: %s — положите его в папку files/", file_path)
        await send_message(chat_id, "Файл временно недоступен, менеджер пришлёт его отдельно.")
