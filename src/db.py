import os
import sqlite3
from typing import List

from .config import DB_PATH


def ensure_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS subscribers (
                chat_id INTEGER PRIMARY KEY
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_subscriber(chat_id: int):
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(
            "INSERT OR IGNORE INTO subscribers (chat_id) VALUES (?)",
            (chat_id,),
        )
        conn.commit()
    finally:
        conn.close()


def remove_subscriber(chat_id: int):
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("DELETE FROM subscribers WHERE chat_id = ?", (chat_id,))
        conn.commit()
    finally:
        conn.close()


def get_subscribers() -> List[int]:
    conn = sqlite3.connect(DB_PATH)
    try:
        cur = conn.execute("SELECT chat_id FROM subscribers")
        return [row[0] for row in cur.fetchall()]
    finally:
        conn.close()
