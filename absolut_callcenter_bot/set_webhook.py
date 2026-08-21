"""
Одноразовый скрипт: сообщает Telegram, куда слать обновления.
Запустите после деплоя: python set_webhook.py https://ваш-домен.com/webhook
"""
import sys
import httpx
from config import TELEGRAM_TOKEN

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Использование: python set_webhook.py https://ваш-домен.com/webhook")
        sys.exit(1)

    url = sys.argv[1]
    resp = httpx.post(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/setWebhook",
        json={"url": url},
    )
    print(resp.status_code, resp.text)
