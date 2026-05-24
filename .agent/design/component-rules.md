# Component Rules — Frontend/UI/UX Agent OS

Этот документ описывает правила проектирования и именования UI-компонентов.

---

## 1. Структура и Типизация
Каждый UI-компонент должен быть написан на TypeScript со строго описанными интерфейсами пропсов (Props):
```typescript
interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'glass';
  size?: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
}
```

---

## 2. Использование Tailwind CSS
- **Токенизация**: Использовать только классы Tailwind, маппящиеся на наши токены (например, `bg-background-deep`, `text-text-primary`, `rounded-lg`).
- **Сложные состояния**: Активно использовать селекторы состояний `hover:`, `focus-visible:`, `active:`, `disabled:`. Focus-state должен быть всегда четко виден по Accessibility Gate.
- **Произвольные значения**: Избегать произвольных значений типа `h-[47px]` или `bg-[#123456]`. Используйте сетку отступов.

---

## 3. Storybook и Тестирование
Перед коммитом в репозиторий для каждого интерактивного компонента должна быть написана история Storybook (`.stories.tsx`), где проверяются все состояния (Loading, Disabled, Hover).
