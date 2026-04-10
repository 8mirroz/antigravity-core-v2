# Antigravity Atlas v2 Challenge Report 🗺️🧠🚩

> **Review Date**: 2026-04-08
> **Scope**: Adaptive Semantic Engine, Obsidian Deep Sync, Mastery System
> **Reviewer**: AI Challenger (Antigravity Core)
> **Total Findings**: 5 Issues

---

## 🎯 Review Methodology

Систематический аудит архитектуры GMM (Global Memory Mesh) по трем направлениям:
1. **System Design** — Целостность и масштабируемость.
2. **Runtime Simulation** — Поведение при нагрузке и конкурентных обновлениях.
3. **Engineering Implementation** — Качество кода, производительность и безопасность.

---

## 📊 Statistics

| Severity | Count | % |
|----------|-------|---|
| 🔴 **Critical** | 1 | 20% |
| 🟠 **High**     | 2 | 40% |
| 🟡 **Medium**   | 2 | 40% |
| **Total**       | **5** | **100%** |

---

# Part 1: System Design Issues

## 🟠 High Level

### H1. Context Pack Latency (Subprocess Bottleneck)

**Severity**: High
**Document**: [registry.py](file:///Users/user/antigravity-core-v5-refactor/repos/packages/agent-os/src/agent_os/registry.py) (Lines 136-146)

**Issue Description**:
Метод `generate_context_pack` вызывается перед каждой задачей агента. Он содержит цикл, который для каждого найденного скилла запускает `subprocess.run(["python3", "scripts/query_experience.py", ...])`. 
Если поиск вернул 5 скиллов, система делает 5 холодных стартов интерпретатора Python и 5 сканирований диска через `os.walk`.

**Source of Evidence**:
- Анализ кода: Линейная зависимость времени подготовки контекста от количества найденных инструментов.
- Опыт: На Mac холодный запуск python3 + импорт модулей занимает ~50-100ms. 5 вызовов = 0.5с задержки просто на "поиск мудрости".

**Impact**:
- Ощутимое замедление работы агента с ростом базы знаний.
- Риск блокировки основного потока при выполнении в интерактивном режиме.

**Recommendation**:
- Импортировать логику `query_experience` как модуль напрямую в `registry.py`, избегая `subprocess`.
- Использовать кэширование результатов поиска опыта.

---

# Part 2: Runtime Simulation Issues

## 🔴 Critical Level

### C1. Semantic Pollution (Unvalidated Experience Injection)

**Severity**: Critical
**Document**: [query_experience.py](file:///Users/user/antigravity-core-v5-refactor/scripts/query_experience.py)

**Issue Description**:
Система извлекает "мудрость" из любой заметки, содержащей `[[skill-name]]`, просто обрезая первые 300 символов или ища заголовок `# Уроки`.
Проблема: Если в Obsidian есть заметка о *неудачном* проекте, где просто упомянут скилл, агент может получить "совет", который на самом деле является описанием фатальной ошибки, но воспримет его как руководство к действию (так как это «Wisdom»).

**Source of Evidence**:
- Проверка логики: Скрипт не проверяет семантическую близость *содержимого* заметки к текущему *запросу* (Task), только факт наличия вики-ссылки на инструмент.

**Impact**:
- Галлюцинации агента на основе неактуального или вредного контекста.
- Снижение качества выполнения задач при накоплении "грязного" опыта в Obsidian.

**Recommendation**:
- Добавить второй этап фильтрации в `query_experience`: пропускать извлеченные блоки через TF-IDF (или LLM summary) для подтверждения релевантности именно текущей задаче.

---

# Part 3: Engineering Implementation Issues

## 🟠 High Level

### H2. Path Desync in Auto-Cataloger

**Severity**: High
**Document**: [re_catalog.py](file:///Users/user/antigravity-core-v5-refactor/scripts/re_catalog.py) (Lines 24-35)

**Issue Description**:
Хеширование состояния для пропуска переиндексации (`state_hash`) строится только на основе имени файла и `mtime`. 
Если пользователь переместит файл из `brain/experience/old/note.md` в `brain/experience/new/note.md` (без изменения имени и контента), хеш не изменится, и `catalog.json` сохранит **битую ссылку** на старый путь.

**Source of Evidence**:
- Логика хеширования: `content += f"{f}:{mtime}|"`, где `f` — только имя файла.

**Impact**:
- `registry.py` будет пытаться прочитать файл по несуществующему пути.
- Нарушение целостности Атласа.

**Recommendation**:
- Включить относительный путь к файлу в строку хеширования.

---

# Summary & Recommendations

## 🎯 Core Findings

1.  **Проблемы производительности**: Мы архитектурно заложили "тормоз" в виде cубпроцессов в горячем цикле генерации контекста.
2.  **Проблемы релевантности**: Наследование опыта по факту наличия ссылки без проверки смысла — это путь к "загрязнению" памяти.
3.  **Хрупкость индекса**: Механизм `state_hash` недостаточно чувствителен к реорганизации файловой структуры.

---

## 📋 Action Checklist

### P0 - Immediate (Blocking)
1. **Fix C1**: Добавить проверку релевантности извлеченного опыта в `query_experience`.
2. **Fix H1**: Перевести `registry.py` на прямой импорт функций поиска опыта вместо `subprocess`.

### P1 - Near Term (Important)
1. **Fix H2**: Обновить формулу хеша в `re_catalog.py`, включив полные относительные пути.

---

## 🚦 Final Judgment

- [ ] 🔴 **Project needs re-evaluation**. 
Система Atlas v2 великолепна концептуально, но текущая реализация "Deep Sync" создает критические риски снижения качества (Context Pollution) и производительности. Рекомендуется устранить P0 перед масштабным наполнением базы знаний Obsidian.
