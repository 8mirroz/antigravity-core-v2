# TELEGRAM_STACK_GUIDE

Минимальный стек для Telegram решений.

## Бот
1. Python + `aiogram 3.x`
2. Конфиг через Pydantic
3. Router pattern + middleware

## Mini App
1. React + Telegram WebApp SDK 7.0+
2. `WebApp.ready()` и `WebApp.expand()` на старте
3. Темы через `--tg-theme-*` переменные

## Платежи
1. Telegram Stars для цифровых товаров
2. TON Connect для web3
3. Идемпотентность и валидация на сервере

