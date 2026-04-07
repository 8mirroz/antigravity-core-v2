# Python FastAPI Template

Production-ready FastAPI service baseline. Stack: Python 3.12, FastAPI, SQLAlchemy, Alembic, Pydantic v2.

## Structure

```
├── main.py              # App entrypoint
├── app/
│   ├── api/router.py    # Route registration
│   ├── core/config.py   # Settings (pydantic-settings)
│   └── core/logging.py  # Structured logging
├── requirements.txt
└── .env.example
```

## Quick Start

```bash
cp .env.example .env
pip install -r requirements.txt
uvicorn main:app --reload
# → http://localhost:8000/health
# → http://localhost:8000/docs
```

## Checklist

- [ ] Rename project in `.env` and `config.py`
- [ ] Add DB models to `app/models/`
- [ ] Add Alembic: `alembic init alembic`
- [ ] Add auth if needed
- [ ] Set `DEBUG=false` in production
