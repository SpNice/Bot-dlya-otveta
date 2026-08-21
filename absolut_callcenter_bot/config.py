import os
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
MANAGER_CHAT_ID = os.environ["MANAGER_CHAT_ID"]

# Пути к файлам, которые бот рассылает клиентам.
# Положите реальные файлы в папку files/ под этими именами
# (или поменяйте пути здесь на свои).
CATALOG_FILE_PATH = "files/catalog.pdf"
REQUISITES_FILE_PATH = "files/requisites.pdf"

# Прайс-лист отдаётся клиенту ссылкой, а не файлом
PRICE_LIST_URL = "https://effulgent-squirrel-b8e3b3.netlify.app"

DB_PATH = os.environ.get("DB_PATH", "callcenter.db")

MODEL_NAME = "claude-sonnet-4-6"

anthropic_client = Anthropic(api_key=ANTHROPIC_API_KEY)
