from config import PRICE_LIST_URL

# Это сообщение уходит клиенту как есть, без прогона через Claude —
# фиксированный формат с эмодзи, чтобы выглядело одинаково стабильно
# при каждой отправке.

PRICE_LIST_TEMPLATES = {
    "ru": (
        "Здравствуйте! 👋😊\n"
        "Добро пожаловать! Рады видеть вас 💙\n\n"
        "📄 Это наш прайс-лист — нажмите для просмотра:\n"
        f"🔗 {PRICE_LIST_URL} 🚀"
    ),
    "uz": (
        "Assalomu alaykum! 👋😊\n"
        "Xush kelibsiz! Sizni ko'rganimizdan xursandmiz 💙\n\n"
        "📄 Bu bizning narxlar ro'yxatimiz — ko'rish uchun bosing:\n"
        f"🔗 {PRICE_LIST_URL} 🚀"
    ),
    "en": (
        "Hello! 👋😊\n"
        "Welcome! Great to see you 💙\n\n"
        "📄 Here's our price list — tap to view:\n"
        f"🔗 {PRICE_LIST_URL} 🚀"
    ),
}


def get_price_list_message(language: str) -> str:
    return PRICE_LIST_TEMPLATES.get(language, PRICE_LIST_TEMPLATES["ru"])
