import os

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN env variable is not set")

DB_PATH = os.getenv("DB_PATH", "/app/data/db.sqlite3")
