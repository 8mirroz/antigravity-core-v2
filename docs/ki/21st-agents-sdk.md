# 21st Agents SDK — заметки для Antigravity

## Зачем
21st Agents SDK — инфраструктура для запуска и деплоя CLI-агентов (sandbox, credentials, UI, observability). Это полезно, когда хочется быстро “упаковать” агента (в т.ч. дизайн-агента) без самостоятельной сборки прод-рантайма.

## Ключи и логин
- CLI хранит креды в `~/.an/credentials`.
- Для non-interactive сценариев используйте `API_KEY_21ST` (добавлен в `.env.example` как пустой шаблон).

Команды (reference):
```bash
npx @21st-sdk/cli login

# non-interactive
API_KEY_21ST=an_sk_... npx @21st-sdk/cli login --api-key $API_KEY_21ST
```

## Структура проекта
Минимально ожидается папка `agents/<slug>/` и entrypoint:
- `agents/<slug>/index.ts` (или `index.js`)

Деплой:
```bash
npx @21st-sdk/cli deploy
npx @21st-sdk/cli deploy --agent <slug>
```

## Подключение сторонних MCP серверов
Для 21st Agents сторонние MCP сервера подключаются через sibling файл:
- `agents/<slug>/.mcp.json` (рядом с entrypoint)

Важно:
- Не хардкодить секреты в `.mcp.json`.
- Использовать placeholders `${VAR}` и задавать env vars через dashboard/CLI.

## Next.js token route (reference)
Рекомендуемый путь — token exchange server-side (через `createTokenHandler`), чтобы секретный ключ не попадал в браузер.

