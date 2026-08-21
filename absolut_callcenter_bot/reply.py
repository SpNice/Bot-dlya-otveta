import logging
from config import anthropic_client, MODEL_NAME

logger = logging.getLogger(__name__)

REPLY_SYSTEM_TEMPLATE = """Ты сотрудник кол-центра компании "Абсолют".
Напиши короткий, вежливый ответ клиенту СТРОГО на языке: {language}.
Не придумывай факты — используй только то, что дано в блоке ФАКТЫ.
Не используй markdown и смайлы через силу — только по смыслу, умеренно."""

FALLBACK_REPLY = {
    "ru": "Спасибо за обращение! Мы уточним информацию и вернёмся с ответом.",
    "uz": "Murojaatingiz uchun rahmat! Ma'lumotni aniqlab, tez orada javob beramiz.",
    "en": "Thank you for reaching out! We'll check and get back to you shortly.",
}


def generate_reply(intent_type: str, language: str, facts: str) -> str:
    try:
        response = anthropic_client.messages.create(
            model=MODEL_NAME,
            max_tokens=300,
            system=REPLY_SYSTEM_TEMPLATE.format(language=language),
            messages=[{"role": "user", "content": f"Тип запроса: {intent_type}\nФАКТЫ: {facts}"}],
        )
        return response.content[0].text.strip()
    except Exception:
        logger.exception("Не удалось сгенерировать ответ (type=%s, lang=%s)", intent_type, language)
        return FALLBACK_REPLY.get(language, FALLBACK_REPLY["ru"])
