import asyncio
import asyncpg
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# === Your settings ===
from credentials import BOT_TOKEN, DB_URL

# === DB ===
async def init_db():
    try:
        conn = await asyncpg.connect(DB_URL)
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id SERIAL PRIMARY KEY,
                tg_id BIGINT UNIQUE,
                name TEXT
            )
        """)
        await conn.close()
        print("✅ Database initialized successfully.")
    except Exception as e:
        print("❌ DB init failed:", e)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    conn = await asyncpg.connect(DB_URL)
    await conn.execute("""
        INSERT INTO users (tg_id, name)
        VALUES ($1, $2)
        ON CONFLICT (tg_id) DO UPDATE SET name = EXCLUDED.name
    """, user.id, user.full_name)
    await conn.close()
    await update.message.reply_text(f"Hello, {user.first_name}! 👋")

def main():
    # Manually run async init only once
    asyncio.run(init_db())

    # Create the app (sync context)
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))

    # Ensure event loop exists (Python 3.14)
    asyncio.set_event_loop(asyncio.new_event_loop())

    print("Bot is running... Press Ctrl+C to stop.")
    app.run_polling()

if __name__ == "__main__":
    main()
