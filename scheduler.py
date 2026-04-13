"""
scheduler.py — Daily morning reminder job for the Events Reminder Bot.

Registered in bot.py via JobQueue.run_daily() at 08:00 AM Israel time.

Steps each morning:
  1. Delete all events that expired before today (auto-cleanup).
  2. Query remaining upcoming events (now includes the user's language).
  3. Group by chat_id and send each chat one consolidated message in their
     chosen language (English or Hebrew).
"""

import logging
from collections import defaultdict
from datetime import date

from telegram.ext import ContextTypes

import database
from strings import t

logger = logging.getLogger(__name__)

DATE_FORMAT = "%d/%m/%Y"


async def send_morning_reminders(context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    1. Auto-delete all events that expired before today.
    2. Fetch remaining upcoming events with per-chat language.
    3. Send each chat a translated consolidated reminder.
    """
    # ── step 1: clean up expired events ───────────────────────────────────────
    deleted = database.delete_expired_events()
    if deleted:
        logger.info("Auto-cleaned %d expired event(s) before sending reminders.", deleted)

    # ── step 2: fetch upcoming events ─────────────────────────────────────────
    # Columns: (chat_id, event_date, description, lang)
    all_events = database.get_all_upcoming_events()

    if not all_events:
        logger.info("Morning reminder job: no upcoming events found.")
        return

    # Group events by chat; remember each chat's language
    by_chat:   dict[int, list[tuple[str, str]]] = defaultdict(list)
    chat_lang: dict[int, str]                   = {}

    for chat_id, event_date_str, description, lang in all_events:
        by_chat[chat_id].append((event_date_str, description))
        chat_lang[chat_id] = lang   # same for all rows of a chat; last write wins

    # ── step 3: send reminders ────────────────────────────────────────────────
    today = date.today()

    for chat_id, events in by_chat.items():
        lang  = chat_lang.get(chat_id, "en")
        lines = [t(lang, "reminder_header")]

        for event_date_str, description in events:
            event_date = date.fromisoformat(event_date_str)
            days_left  = (event_date - today).days
            formatted  = event_date.strftime(DATE_FORMAT)

            if days_left == 0:
                label = t(lang, "reminder_today")
            elif days_left == 1:
                label = t(lang, "reminder_tomorrow")
            else:
                label = t(lang, "reminder_days", n=days_left, date=formatted)

            lines.append(f"• {description} — _{label}_")

        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text="\n".join(lines),
                parse_mode="Markdown",
            )
            logger.info(
                "Sent morning reminder to chat_id=%s lang=%s (%d event(s))",
                chat_id, lang, len(events),
            )
        except Exception as exc:
            # Bot may have been blocked by the user — log and move on
            logger.warning("Failed to send reminder to chat_id=%s: %s", chat_id, exc)
