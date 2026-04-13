# ChecklistMaster Bot 📅

A smart Telegram Bot built with Python to manage personal events and daily reminders. 

## Features
- **Daily Reminders:** Sends a summary of upcoming events every morning at 08:00 AM.
- **Bilingual Support:** Full support for Hebrew and English (selectable via UI).
- **Auto-Cleanup:** Automatically deletes expired events to keep the database lean.
- **Easy Entry:** Smart template for adding events quickly.

## Tech Stack
- **Language:** Python 3.x
- **Library:** `python-telegram-bot`
- **Database:** SQLite
- **Scheduling:** `APScheduler`

## Installation & Setup
1. Clone the repository.
2. Install dependencies: `pip install -r requirements.txt`.
3. Create a `.env` file with your `TELEGRAM_TOKEN`.
4. Run `python bot.py`.