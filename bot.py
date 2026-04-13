"""
bot.py — Entry point for MyEventsReminders Bot (@ChecklistMaster_bot).

Reads BOT_TOKEN from .env, initialises the SQLite database, registers all
command and callback handlers, schedules the daily 08:00 AM Israel-time
reminder, and starts polling.

Run:
    python bot.py
"""

import logging
import os
from datetime import time

import pytz
from dotenv import load_dotenv
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    MessageHandler,
    filters,
)

import database
from handlers import (
    add_event,
    delete_event,
    handle_add_reply,
    help_command,
    language_callback,
    list_events,
    start,
)
from scheduler import send_morning_reminders

# ── logging ────────────────────────────────────────────────────────────────────

logging.basicConfig(
    format="%(asctime)s | %(name)-20s | %(levelname)-8s | %(message)s",
    level=logging.INFO,
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

# ── timezone ───────────────────────────────────────────────────────────────────

ISRAEL_TZ    = pytz.timezone("Asia/Jerusalem")
REMINDER_TIME = time(hour=8, minute=0, tzinfo=ISRAEL_TZ)  # 08:00 AM IL


# ── main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise RuntimeError(
            "BOT_TOKEN is not set. "
            "Create a .env file with BOT_TOKEN=<your_token> and try again."
        )

    # Initialise both 'events' and 'users' tables
    database.init_db()
    logger.info("Database initialised at %s", database.DB_PATH)

    app = Application.builder().token(token).build()

    # ── command handlers ───────────────────────────────────────────────────────
    app.add_handler(CommandHandler("start",  start))
    app.add_handler(CommandHandler("help",   help_command))
    app.add_handler(CommandHandler("add",    add_event))
    app.add_handler(CommandHandler("list",   list_events))
    app.add_handler(CommandHandler("delete", delete_event))

    # ── callback: language selection buttons from /start ──────────────────────
    app.add_handler(CallbackQueryHandler(language_callback, pattern=r"^lang:"))

    # ── message handler: ForceReply flow for bare /add ─────────────────────────
    app.add_handler(
        MessageHandler(filters.REPLY & filters.TEXT & ~filters.COMMAND, handle_add_reply)
    )

    # ── scheduled job ──────────────────────────────────────────────────────────
    app.job_queue.run_daily(
        callback=send_morning_reminders,
        time=REMINDER_TIME,
        name="morning_reminders",
    )
    logger.info("Daily reminder scheduled at 08:00 AM Israel time.")

    # ── start polling ──────────────────────────────────────────────────────────
    logger.info("Bot is running. Press Ctrl+C to stop.")
    app.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
