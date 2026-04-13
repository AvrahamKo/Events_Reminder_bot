"""
strings.py — All user-facing text for the Events Reminder Bot.

Structure
---------
STRINGS[lang][key]  → template string (Markdown v1 format)

Keys that accept format kwargs are called with t(lang, key, n=3, date="…")
etc.  Keys with no placeholders are returned as-is.

Supported languages: 'en' (English), 'he' (Hebrew / עברית)
"""

STRINGS: dict[str, dict[str, str]] = {
    # ── English ───────────────────────────────────────────────────────────────
    "en": {
        # /start — language picker header
        "lang_prompt": (
            "🗓 *MyEventsReminders Bot*\n\n"
            "Please choose your language:"
        ),
        # shown after the user taps a language button
        "lang_set": "✅ Language set to *English*.",

        # /help
        "help": (
            "🗓 *MyEventsReminders Bot*\n\n"
            "Commands:\n"
            "• /add `DD/MM/YYYY` _description_ — Save a new event\n"
            "• /list — Show all upcoming events\n"
            "• /delete `<id>` — Remove an event (find the ID with /list)\n"
            "• /help — Show this message\n\n"
            "You will receive a morning reminder every day at 08:00 AM "
            "(Israel time) listing your upcoming events and days remaining."
        ),

        # /add — the placeholder word inside the copy-paste template
        "add_description_word": "description",
        # /add — prompt sent when the command has no arguments
        # {template} is substituted with the two-line date/description block
        "add_prompt": (
            "📝 Please provide the date and description in the following format:\n\n"
            "`{template}`"
        ),

        # parse / validation errors
        "parse_error": (
            "❌ Could not parse your input.\n\n"
            "Expected format:\n"
            "`DD/MM/YYYY`\n"
            "`Event description`"
        ),
        "invalid_date": "❌ Invalid date. Use `DD/MM/YYYY` (e.g. `25/12/2026`).",
        "past_date": "❌ That date is in the past. Please choose a future date.",

        # event saved confirmation  {id} {date} {desc} {days_label}
        "event_saved": (
            "✅ *Event saved!* (ID: `{id}`)\n"
            "📅 {date} — {desc}\n"
            "⏳ {days_label}"
        ),

        # day-count labels  {n} for count, plain strings for zero/one
        "days_today":    "Today! 🎉",
        "days_tomorrow": "Tomorrow! ⏰",
        "days_left":     "{n} days left",   # {n} = number of days

        # /list
        "no_events":    "📭 No upcoming events.\nAdd one with `/add DD/MM/YYYY description`.",
        "list_header":  "📋 *Your Upcoming Events:*\n",
        "list_footer":  "\nUse `/delete <id>` to remove an event.",

        # /delete
        "delete_usage":     "Usage: `/delete <event_id>`\nFind the ID with /list.",
        "deleted":          "🗑 Event `{id}` deleted.",             # {id}
        "delete_not_found": "❌ Event `{id}` not found or does not belong to this chat.",

        # morning reminder
        "reminder_header":   "☀️ *Good morning! Here are your upcoming events:*\n",
        "reminder_today":    "Today! 🎉",
        "reminder_tomorrow": "Tomorrow! ⏰",
        "reminder_days":     "{n} days left ({date})",  # {n} {date}
    },

    # ── Hebrew / עברית ────────────────────────────────────────────────────────
    "he": {
        # /start — language picker header
        "lang_prompt": (
            "🗓 *MyEventsReminders Bot*\n\n"
            "אנא בחר שפה:"
        ),
        "lang_set": "✅ השפה הוגדרה ל*עברית*.",

        # /help
        "help": (
            "🗓 *MyEventsReminders Bot*\n\n"
            "פקודות:\n"
            "• /add `DD/MM/YYYY` _תיאור_ — שמור אירוע חדש\n"
            "• /list — הצג את כל האירועים הקרובים\n"
            "• /delete `<id>` — מחק אירוע (מצא את המספר עם /list)\n"
            "• /help — הצג הודעה זו\n\n"
            "תקבל תזכורת בוקר בכל יום בשעה 08:00 (שעון ישראל) "
            "עם רשימת האירועים הקרובים וכמה ימים נותרו."
        ),

        "add_description_word": "תיאור",
        "add_prompt": (
            "📝 אנא מלא את הפרטים בפורמט הבא:\n\n"
            "`{template}`"
        ),

        "parse_error": (
            "❌ לא ניתן לנתח את הקלט.\n\n"
            "פורמט נדרש:\n"
            "`DD/MM/YYYY`\n"
            "`תיאור האירוע`"
        ),
        "invalid_date": "❌ תאריך לא תקין. השתמש ב-`DD/MM/YYYY` (לדוגמה: `25/12/2026`).",
        "past_date":    "❌ התאריך כבר עבר. אנא בחר תאריך עתידי.",

        "event_saved": (
            "✅ *האירוע נשמר!* (מספר: `{id}`)\n"
            "📅 {date} — {desc}\n"
            "⏳ {days_label}"
        ),

        "days_today":    "היום! 🎉",
        "days_tomorrow": "מחר! ⏰",
        "days_left":     "עוד {n} ימים",

        "no_events":   "📭 אין אירועים קרובים.\nהוסף עם `/add DD/MM/YYYY תיאור`.",
        "list_header": "📋 *האירועים הקרובים שלך:*\n",
        "list_footer": "\nהשתמש ב-`/delete <id>` למחיקת אירוע.",

        "delete_usage":     "שימוש: `/delete <מספר_אירוע>`\nמצא את המספר עם /list.",
        "deleted":          "🗑 אירוע `{id}` נמחק.",
        "delete_not_found": "❌ אירוע `{id}` לא נמצא או לא שייך לצ'אט זה.",

        "reminder_header":   "☀️ *בוקר טוב! הנה האירועים הקרובים שלך:*\n",
        "reminder_today":    "היום! 🎉",
        "reminder_tomorrow": "מחר! ⏰",
        "reminder_days":     "עוד {n} ימים ({date})",
    },
}

DEFAULT_LANG = "en"
SUPPORTED_LANGS = frozenset(STRINGS.keys())


def t(lang: str, key: str, **kwargs: object) -> str:
    """
    Return the translated string for *key* in *lang*.
    Falls back to DEFAULT_LANG if *lang* is not recognised.
    Any keyword arguments are substituted via str.format().
    """
    lang = lang if lang in SUPPORTED_LANGS else DEFAULT_LANG
    text: str = STRINGS[lang][key]
    return text.format(**kwargs) if kwargs else text
