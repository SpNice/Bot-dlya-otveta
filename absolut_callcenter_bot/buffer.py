import asyncio
from collections import defaultdict

# Сколько секунд ждать тишины от клиента, прежде чем обрабатывать сообщение
DEBOUNCE_SECONDS = 4

_buffers: dict[int, list[str]] = defaultdict(list)
_timers: dict[int, asyncio.Task] = {}


async def add_message(chat_id: int, text: str, on_ready):
    """
    Добавляет сообщение в буфер клиента и (пере)запускает таймер.
    Если клиент присылает несколько сообщений подряд, таймер каждый раз
    сбрасывается — обработка запускается только когда клиент "замолчал"
    на DEBOUNCE_SECONDS секунд.
    """
    _buffers[chat_id].append(text)

    if chat_id in _timers:
        _timers[chat_id].cancel()

    _timers[chat_id] = asyncio.create_task(_wait_and_process(chat_id, on_ready))


async def _wait_and_process(chat_id: int, on_ready):
    try:
        await asyncio.sleep(DEBOUNCE_SECONDS)
    except asyncio.CancelledError:
        # Таймер был сброшен новым сообщением — просто выходим,
        # новый _wait_and_process уже запущен
        return

    full_text = "\n".join(_buffers[chat_id])
    _buffers[chat_id] = []
    _timers.pop(chat_id, None)

    if full_text.strip():
        await on_ready(chat_id, full_text)
