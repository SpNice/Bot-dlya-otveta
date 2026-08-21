import json
import logging
from config import anthropic_client, MODEL_NAME

logger = logging.getLogger(__name__)

CLASSIFY_SYSTEM = """Ты классификатор запросов кол-центра компании "Абсолют".
Определи тип запроса и язык, на котором писал клиент. Верни ТОЛЬКО JSON без пояснений и без markdown, без ```:
{
  "type": "price_list" | "availability" | "delivery" | "requisites" | "complaint" | "order_status" | "dealer_request" | "general",
  "language": "uz" | "ru" | "en",
  "product": "название товара или null",
  "order_id": "номер заказа или null",
  "region": "регион, если упомянут (дилерство), иначе null"
}
Если в сообщении есть слова про дилерство, представительство, регион+сотрудничество — это dealer_request.
Если язык определить не удалось — ставь "ru"."""

FALLBACK_INTENT = {
    "type": "general",
    "language": "ru",
    "product": None,
    "order_id": None,
    "region": None,
}


def classify_intent(text: str) -> dict:
    try:
        response = anthropic_client.messages.create(
            model=MODEL_NAME,
            max_tokens=200,
            system=CLASSIFY_SYSTEM,
            messages=[{"role": "user", "content": text}],
        )
        raw = response.content[0].text.strip()
        # На случай если модель всё же обернёт в ```json ... ```
        raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        data = json.loads(raw)

        # Подстраховка на случай отсутствующих ключей
        for key in FALLBACK_INTENT:
            data.setdefault(key, FALLBACK_INTENT[key])
        return data
    except Exception:
        logger.exception("Не удалось классифицировать сообщение: %r", text)
        return dict(FALLBACK_INTENT)
