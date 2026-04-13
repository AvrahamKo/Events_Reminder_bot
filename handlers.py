"""
handlers.py — Telegram command handlers for the Events Reminder Bot.

Commands
--------
/start   — Language picker (inline keyboard); always shown first.
/help    — Help text in the user's saved language.
/add     — /add DD/MM/YYYY <description>
             With no arguments → sends a translated copy-paste template
             + ForceReply so the user fills it in and replies.
/list    — Upcoming events for this chat.
/delete  — /delete <event_id>

Callbacks
---------
language_callback — handles the "עברית" / "English" inline button taps
                    from /start.  Pattern: "lang:<code>"

ForceReply flow
---------------
handle_add_reply() fires when the user replies to any bot message.  It
checks that the reply is directed at this bot, then calls _parse_and_save().
"""

import re
from datetime import date, datetime

from telegram import ForceReply, InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ContextTypes

import database
from strings import t

# ── constants ──────────────────────────────────────────────────────────────────

DATE_FORMAT = "%d/%m/%Y"

# Accepts:  DD/MM/YYYY<one or more whitespace / newline chars><description>
# re.DOTALL lets . and {n}+ match newlines so multi-line descriptions work.
_ADD_PATTERN = re.compile(r"^(\d{2}/\d{2}/\d{4})[\s\n]+(.+)$", re.DOTALL)

# Inline keyboard shown by /start
_LANG_KEYBOARD = InlineKeyboardMarkup([
    [
        InlineKeyboardButton("English 🇬🇧", callback_data="lang:en"),
        InlineKeyboardButton("עברית 🇮🇱",    callback_data="lang:he"),
    ]
])


# ── helpers ────────────────────────────────────────────────────────────────────

def _days_label(lang: str, days: int) -> str:
    """Human-readable, translated label for days remaining."""
    if days == 0:
        return t(lang, "days_today")
    if days == 1:
        return t(lang, "days_tomorrow")
    return t(lang, "days_left", n=days)


async def _parse_and_save(update: Update, raw: str, lang: str) -> None:
    """
    Shared save logic used by both /add (with args) and the ForceReply handler.

    Parses *raw* as "DD/MM/YYYY <description>" (space or newline separated),
    validates the date, persists the event, and replies with a confirmation —
    all messages sent in *lang*.
    """
    match = _ADD_PATTERN.match(raw.strip())
    if not match:
        await update.message.reply_text(
            t(lang, "parse_error"),
            parse_mode="Markdown",
        )
        return

    date_str, description = match.group(1), match.group(2).strip()

    try:
        event_date = datetime.strptime(date_str, DATE_FORMAT).date()
    except ValueError:
        await update.message.reply_text(
            t(lang, "invalid_date"),
            parse_mode="Markdown",
        )
        return

    if event_date < date.today():
        await update.message.reply_text(t(lang, "past_date"))
        return

    event_id = database.add_event(
        update.effective_chat.id,
        event_date.isoformat(),
        description,
    )
    days_left = (event_date - date.today()).days

    await update.message.reply_text(
        t(lang, "event_saved",
          id=event_id,
          date=date_str,
          desc=description,
          days_label=_days_label(lang, days_left)),
        parse_mode="Markdown",
    )


# ── handlers ───────────────────────────────────────────────────────────────────

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    Show the language-selection inline keyboard.
    The prompt text itself is shown in both languages so new users understand it.
    """
    # Show a bilingual prompt so the picker is self-explanatory before any
    # language is chosen.
    prompt = (
        "🗓 *MyEventsReminders Bot*\n\n"
        "Please choose your language / אנא בחר שפה:"
    )
    await update.message.reply_text(
        prompt,
        parse_mode="Markdown",
        reply_markup=_LANG_KEYBOARD,
    )


async def language_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    CallbackQueryHandler for the language buttons.
    Saves the chosen language, then edits the picker message to show the
    full help text in the selected language.
    """
    query = update.callback_query
    await query.answer()  # dismiss the loading spinner on the button

    lang_code = query.data.split(":")[1]          # e.g. "lang:he" → "he"
    chat_id   = query.message.chat_id
    database.set_user_lang(chat_id, lang_code)

    # Replace the picker message with the confirmation + full help text
    confirmation = t(lang_code, "lang_set") + "\n\n" + t(lang_code, "help")
    await query.edit_message_text(
        confirmation,
        parse_mode="Markdown",
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/help — send the help text in the user's saved language."""
    lang = database.get_user_lang(update.effective_chat.id)
    await update.message.reply_text(t(lang, "help"), parse_mode="Markdown")


async def add_event(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    /add [DD/MM/YYYY] [description]

    • With arguments  → parse immediately and save the event.
    • Without arguments → send a pre-filled template in a code block
      (tap-to-copy on mobile) + ForceReply so the user only has to edit
      the template text and hit send.
    """
    lang = database.get_user_lang(update.effective_chat.id)

    if context.args:
        # Inline usage: /add DD/MM/YYYY some description
        raw = " ".join(context.args)
        await _parse_and_save(update, raw, lang)
    else:
        # No args: send the translated copy-paste template
        today_str   = date.today().strftime(DATE_FORMAT)
        desc_word   = t(lang, "add_description_word")   # "description" or "תיאור"
        template    = f"{today_str}\n{desc_word}"

        await update.message.reply_text(
            t(lang, "add_prompt", template=template),
            parse_mode="Markdown",
            reply_markup=ForceReply(
                selective=True,
                input_field_placeholder=template,
            ),
        )


async def handle_add_reply(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """
    MessageHandler target — fires when the user replies to any bot message.

    Handles the ForceReply flow from a bare /add.  Silently ignores replies
    to other users (e.g. in group chats).
    """
    reply_to = update.message.reply_to_message
    if reply_to is None or reply_to.from_user.id != context.bot.id:
        return

    lang = database.get_user_lang(update.effective_chat.id)
    raw  = (update.message.text or "").strip()
    await _parse_and_save(update, raw, lang)


async def list_events(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/list — show all upcoming events for this chat in the user's language."""
    lang   = database.get_user_lang(update.effective_chat.id)
    events = database.get_events(update.effective_chat.id)

    if not events:
        await update.message.reply_text(
            t(lang, "no_events"),
            parse_mode="Markdown",
        )
        return

    today = date.today()
    lines = [t(lang, "list_header")]

    for event_id, event_date_str, description in events:
        event_date = date.fromisoformat(event_date_str)
        days_left  = (event_date - today).days
        formatted  = event_date.strftime(DATE_FORMAT)
        lines.append(
            f"*[{event_id}]* {formatted} — {description}  _{_days_label(lang, days_left)}_"
        )

    lines.append(t(lang, "list_footer"))
    await update.message.reply_text("\n".join(lines), parse_mode="Markdown")


async def delete_event(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """/delete <event_id> — remove an event (only if owned by this chat)."""
    lang = database.get_user_lang(update.effective_chat.id)

    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(
            t(lang, "delete_usage"),
            parse_mode="Markdown",
        )
        return

    event_id = int(context.args[0])
    removed  = database.delete_event(event_id, update.effective_chat.id)

    if removed:
        await update.message.reply_text(
            t(lang, "deleted", id=event_id),
            parse_mode="Markdown",
        )
    else:
        await update.message.reply_text(
            t(lang, "delete_not_found", id=event_id),
            parse_mode="Markdown",
        )
