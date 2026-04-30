# Antigravity Task Routing & Classification (v4.2)

Этот документ определяет правила классификации задач и выбора пути исполнения (Execution Paths) в мультиагентной системе Antigravity.

---

## 📊 Матрица классификации (C1-C5)

| Тип | Название | Описание | Путь (Path) | Основная модель |
|:---|:---|:---|:---|:---|
| **C1** | **Trivial** | 1 файл, без зависимостей, изменение текста/комментариев. | ⚡ Fast | Gemini Flash FREE |
| **C2** | **Simple** | 1-3 файла, локальная логика, добавление тестов. | ⚡ Fast | Qwen 2.5 FREE |
| **C3** | **Medium** | 3-10 файлов, изменение контрактов, интеграция. | 🔧 Quality | DeepSeek V3 FREE |
| **C4** | **Complex** | Кросс-доменные задачи, изменение архитектуры, БД. | 🐝 Swarm | DeepSeek R1 FREE |
| **C5** | **Critical** | Безопасность, платежи, инфраструктура, высокая неопределенность. | 🐝 Swarm | DeepSeek R1 FREE |

---

## 🛤️ Пути исполнения (Execution Paths)

### 1. ⚡ Fast Path (C1 - C2)
- **Цель**: Скорость и минимальный расход токенов.
- **Workflow**: Прямое выполнение + Self-verify.
- **Ralph's Loop**: Отключен (или 1 итерация).
- **Quality Gate**: Автоматические тесты.

### 2. 🔧 Quality Path (C3)
- **Цель**: Надежность и чистота кода.
- **Workflow**: Engineer (DS V3) + Ralph's Loop (3 итерации) + Reviewer.
- **Ralph's Loop**: Обязателен (min 3).
- **Quality Gate**: Код-ревью (`/review-phase`) + CI/CD Smoke.

### 3. 🐝 Swarm Path (C4 - C5)
- **Цель**: Безопасность системы и согласованность архитектуры.
- **Workflow**: Architect (Plan) ➔ Parallel Execution ➔ Reviewer ➔ Council (C5).
- **Handoffs**: Разрешены динамические переходы между ролями.
- **Quality Gate**: Deep Review (`/review-global`) + ADR validation + Governance audit.

---

## 🔄 Правила Handoff (Передачи задач)

1. **Max Depth**: Цепочка передачи не может быть длиннее 2 (A ➔ B ➔ C).
2. **Contract Required**: Каждая передача должна сопровождаться `handoff_contract.json`.
3. **No Cycles**: Запрещена передача задачи агенту, который уже участвовал в этой цепочке.
4. **Timeout**: 10 минут на шаг агента. При превышении — возврат к Оркестратору.

---

## ⚖️ Правила эскалации

- Если **Fast Path** провалил тесты 2 раза ➔ Эскалация в **Quality Path**.
- Если **Quality Gate** отклонил правки 2 раза ➔ Эскалация в **Swarm Path**.
- Если ни одна итерация **Ralph's Loop** не достигла порога (0.88) за 7 попыток ➔ Переключение на Premium модели (Claude 3.5 Opus / GPT-4o).

---

*Версия: 4.2.0 | Согласовано с: configs/orchestrator/router.yaml*
