# Глобальный реестр дизайн-системы

Этот файл (`design-system-registry.md`) является входной точкой (Knowledge Item) для поиска глобальных паттернов, компонентов и стилистических решений, применяемых во всех проектах.

## Индексы ресурсов

| Ресурс | Путь | Описание |
|---|---|---|
| 🧩 Компоненты | [components.md](file:///Users/user/antigravity-core/docs/patterns/design-system/components.md) | UI-элементы: кнопки, карточки, хедеры |
| 🖋 Типографика | [typography.md](file:///Users/user/antigravity-core/docs/patterns/design-system/typography.md) | Шрифты, размеры, line-height |
| 🌈 Цвета | [colors.md](file:///Users/user/antigravity-core/docs/patterns/design-system/colors.md) | Цветовые токены, палитры, dark mode |
| 💻 Сниппеты | [code-snippets/](file:///Users/user/antigravity-core/docs/patterns/design-system/code-snippets/) | Готовые .tsx/.css файлы |
| 🖼 Референсы | [references/](file:///Users/user/antigravity-core/docs/patterns/design-system/references/) | Скриншоты, Figma, визуальные примеры |
| 📒 Obsidian | [AI Projects/design-system](file:///Users/user/Documents/Obsidian%20Vault/AI%20Projects/design-system/00-overview.md) | Планирование и история в Obsidian |

## Архитектурные принципы
1. Все проекты должны стремиться к переиспользованию компонентов из этого реестра.
2. При отсутствии нужного компонента — спроектировать, утвердить и добавить через `/save-pattern`.
3. Стек по умолчанию: **Next.js + TypeScript + Tailwind CSS**. При отклонении — указывать явно.
4. Obsidian хранит narrative context; `antigravity-core` — source of truth.

## Как агент должен использовать этот реестр
1. Перед написанием UI-кода — прочитать `components.md` и `colors.md`
2. Если нужного компонента нет — создать по ближайшему паттерну и предложить `/save-pattern`
3. После работы с UI — предложить пользователю сохранить удачные решения

