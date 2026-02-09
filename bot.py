import os
import secrets
import sqlite3
from datetime import datetime
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, ContextTypes, filters

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = os.getenv("CHANNEL_USERNAME")

if not TOKEN or not CHANNEL:
    raise RuntimeError("Set BOT_TOKEN and CHANNEL_USERNAME environment variables")

def init_db():
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_seen TEXT,
            last_seen TEXT,
            message_count INTEGER DEFAULT 0
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            public_id INTEGER,
            user_id INTEGER,
            username TEXT,
            text TEXT,
            created_at TEXT
        )
    """)
    # Ensure public_id exists and is unique even on old DBs
    cur.execute("PRAGMA table_info(messages)")
    cols = {row[1] for row in cur.fetchall()}
    if "public_id" not in cols:
        cur.execute("ALTER TABLE messages ADD COLUMN public_id INTEGER")
    cur.execute("CREATE UNIQUE INDEX IF NOT EXISTS messages_public_id_idx ON messages(public_id)")
    conn.commit()
    conn.close()

def save_user(user_id, username):
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE user_id = ?", (user_id,))
    row = cur.fetchone()
    if row:
        cur.execute(
            "UPDATE users SET username=?, last_seen=?, message_count=message_count+1 WHERE user_id=?",
            (username, now, user_id)
        )
    else:
        cur.execute(
            "INSERT INTO users(user_id, username, first_seen, last_seen, message_count) VALUES(?,?,?,?,1)",
            (user_id, username, now, now)
        )
    conn.commit()
    conn.close()

def save_message(user_id, username, text):
    now = datetime.utcnow().isoformat()
    conn = sqlite3.connect("bot.db")
    cur = conn.cursor()

    # Generate a unique 9-digit public id
    public_id = None
    while public_id is None:
        candidate = secrets.randbelow(900_000_000) + 100_000_000
        cur.execute("SELECT 1 FROM messages WHERE public_id = ?", (candidate,))
        if cur.fetchone() is None:
            public_id = candidate

    cur.execute(
        "INSERT INTO messages(public_id, user_id, username, text, created_at) VALUES(?,?,?,?,?)",
        (public_id, user_id, username, text, now)
    )
    conn.commit()
    conn.close()
    return public_id

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Напиши сообщение — оно будет анонимно опубликовано в канале."
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text = update.message.text

    username = user.username or ""
    save_user(user.id, username)
    public_id = save_message(user.id, username, text)

    await context.bot.send_message(chat_id=CHANNEL, text=f"#{public_id}\n{text}")
    await update.message.reply_text(f"Готово! Сообщение отправлено в канал. ID: #{public_id}")

def main():
    init_db()
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Бот запущен...")
    app.run_polling()

if __name__ == "__main__":
    main()
