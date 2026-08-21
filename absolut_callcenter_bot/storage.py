import sqlite3
import threading
from datetime import datetime
from config import DB_PATH

_local = threading.local()


def _get_conn():
    if not hasattr(_local, "conn"):
        _local.conn = sqlite3.connect(DB_PATH)
        _local.conn.execute("PRAGMA journal_mode=WAL")
    return _local.conn


def init_db():
    conn = _get_conn()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER NOT NULL,
        role TEXT NOT NULL,
        text TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER NOT NULL,
        region TEXT,
        raw_text TEXT NOT NULL,
        created_at TEXT NOT NULL
    );

    -- Заполните реальными остатками: product | quantity
    CREATE TABLE IF NOT EXISTS stock (
        product TEXT PRIMARY KEY,
        quantity INTEGER NOT NULL
    );

    -- Заполните реальными заказами: order_id | status
    CREATE TABLE IF NOT EXISTS orders (
        order_id TEXT PRIMARY KEY,
        status TEXT NOT NULL
    );
    """)
    conn.commit()


def save_message(chat_id: int, role: str, text: str):
    conn = _get_conn()
    conn.execute(
        "INSERT INTO messages (chat_id, role, text, created_at) VALUES (?, ?, ?, ?)",
        (chat_id, role, text, datetime.utcnow().isoformat()),
    )
    conn.commit()


def get_recent_messages(chat_id: int, limit: int = 20) -> list[dict]:
    conn = _get_conn()
    rows = conn.execute(
        "SELECT role, text FROM messages WHERE chat_id = ? ORDER BY id DESC LIMIT ?",
        (chat_id, limit),
    ).fetchall()
    rows.reverse()
    return [{"role": role, "content": text} for role, text in rows]


def save_lead(chat_id: int, region: str | None, raw_text: str):
    conn = _get_conn()
    conn.execute(
        "INSERT INTO leads (chat_id, region, raw_text, created_at) VALUES (?, ?, ?, ?)",
        (chat_id, region, raw_text, datetime.utcnow().isoformat()),
    )
    conn.commit()


def get_availability(product: str | None) -> str:
    if not product:
        return "Клиент не уточнил название товара — нужно уточнить, какой товар интересует."

    conn = _get_conn()
    row = conn.execute(
        "SELECT product, quantity FROM stock WHERE LOWER(product) LIKE ?",
        (f"%{product.lower()}%",),
    ).fetchone()

    if row:
        name, qty = row
        return f"Товар '{name}': в наличии {qty} шт."
    return f"Товар '{product}' не найден в остатках, нужно уточнить у менеджера."


def get_order_status(order_id: str | None) -> str:
    if not order_id:
        return "Клиент не указал номер заказа — нужно уточнить номер."

    conn = _get_conn()
    row = conn.execute(
        "SELECT status FROM orders WHERE order_id = ?", (order_id,)
    ).fetchone()

    if row:
        return f"Заказ №{order_id}: статус — {row[0]}"
    return f"Заказ №{order_id} не найден в системе."
