import logging
from intent import classify_intent
from reply import generate_reply
from telegram_api import send_message, send_document
from storage import save_message, save_lead, get_availability, get_order_status, get_recent_messages
from templates import get_price_list_message
from config import (
    CATALOG_FILE_PATH,
    REQUISITES_FILE_PATH,
    MANAGER_CHAT_ID,
    anthropic_client,
    MODEL_NAME,
)

logger = logging.getLogger(__name__)

GENERAL_SYSTEM = """Ты сотрудник кол-центра компании "Абсолют". Отвечай вежливо и по делу,
СТРОГО на языке клиента: {language}. Если не знаешь точного ответа — не выдумывай,
скажи, что уточнишь и передашь менеджеру."""


async def handle_message(chat_id: int, text: str):
    save_message(chat_id, "user", text)

    try:
        intent = classify_intent(text)
    except Exception:
        logger.exception("Ошибка классификации intent для chat_id=%s", chat_id)
        await send_message(chat_id, "Извините, техническая заминка. Менеджер скоро свяжется с вами.")
        await send_message(MANAGER_CHAT_ID, f"⚠️ Ошибка обработки сообщения от {chat_id}:\n{text}")
        return

    lang = intent["language"]
    itype = intent["type"]

    try:
        if itype == "dealer_request":
            await _handle_dealer_request(chat_id, intent, text, lang)

        elif itype == "price_list":
            await send_message(chat_id, get_price_list_message(lang))

        elif itype == "availability":
            facts = get_availability(intent.get("product"))
            reply = generate_reply("availability", lang, facts)
            await send_message(chat_id, reply)

        elif itype == "delivery":
            facts = "По Ташкенту доставка 1-2 дня. По регионам 3-5 дней через транспортные компании. Стоимость зависит от объёма заказа и региона."
            reply = generate_reply("delivery", lang, facts)
            await send_message(chat_id, reply)

        elif itype == "requisites":
            await send_document(chat_id, REQUISITES_FILE_PATH)
            reply = generate_reply("requisites", lang, "Реквизиты отправлены файлом")
            await send_message(chat_id, reply)

        elif itype == "complaint":
            reply = generate_reply(
                "complaint", lang,
                "Обращение принято и передано менеджеру, он свяжется в ближайшее время"
            )
            await send_message(chat_id, reply)
            await send_message(MANAGER_CHAT_ID, f"⚠️ Жалоба от {chat_id}:\n{text}")

        elif itype == "order_status":
            facts = get_order_status(intent.get("order_id"))
            reply = generate_reply("order_status", lang, facts)
            await send_message(chat_id, reply)

        else:
            reply = await _general_reply(chat_id, text, lang)
            await send_message(chat_id, reply)

        save_message(chat_id, "assistant", "[ответ отправлен]")

    except Exception:
        logger.exception("Ошибка обработки intent=%s для chat_id=%s", itype, chat_id)
        await send_message(chat_id, "Извините, техническая заминка. Менеджер скоро свяжется с вами.")
        await send_message(MANAGER_CHAT_ID, f"⚠️ Ошибка при обработке intent={itype} от {chat_id}:\n{text}")


async def _handle_dealer_request(chat_id: int, intent: dict, raw_text: str, lang: str):
    save_lead(chat_id, intent.get("region"), raw_text)
    await send_message(
        MANAGER_CHAT_ID,
        f"🆕 Заявка на дилерство\nРегион: {intent.get('region') or 'не указан'}\n"
        f"Chat ID: {chat_id}\nТекст: {raw_text}",
    )
    await send_document(chat_id, CATALOG_FILE_PATH)
    await send_message(chat_id, get_price_list_message(lang))
    reply = generate_reply(
        "dealer_request", lang,
        "Заявка на дилерство принята, каталог отправлен файлом, прайс-лист отправлен ссылкой, менеджер свяжется в ближайшее время"
    )
    await send_message(chat_id, reply)


async def _general_reply(chat_id: int, text: str, lang: str) -> str:
    """Свободный ответ с учётом истории переписки — для вопросов вне типовых веток."""
    history = get_recent_messages(chat_id, limit=10)
    messages = [m for m in history if m["role"] in ("user", "assistant")]
    messages.append({"role": "user", "content": text})

    response = anthropic_client.messages.create(
        model=MODEL_NAME,
        max_tokens=400,
        system=GENERAL_SYSTEM.format(language=lang),
        messages=messages,
    )
    return response.content[0].text.strip()
