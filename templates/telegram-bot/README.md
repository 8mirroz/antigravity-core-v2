# Telegram Bot Template

aiogram 3.x + FastAPI webhook-ready baseline.

## Structure

```
├── bot.py                    # Entrypoint (polling)
├── bot/
│   ├── core/config.py        # Settings
│   └── handlers/common.py    # /start, /help
├── requirements.txt
└── .env.example
```

## Quick Start

```bash
cp .env.example .env
# Set BOT_TOKEN in .env
pip install -r requirements.txt
python bot.py
```

## Checklist

- [ ] Set `BOT_TOKEN` in `.env`
- [ ] Add handlers to `bot/handlers/`
- [ ] Register routers in `bot.py`
- [ ] Switch to webhook for production (add FastAPI + `/webhook` endpoint)
- [ ] Add FSM states for multi-step flows
