# Antigravity v4: Hybrid Intelligence Blueprint

Этот документ описывает следующую стадию развития системы: переход от чисто облачной мультиагентности к **гибридной модели (Cloud + Local)** и консолидацию архитектуры. 

Основные цели:
1. **Экономия и Приватность**: Выполнение простых (C1-C2) задач локально на Mac mini M1 (Ollama).
2. **Консолидация**: Переезд из `sandbox/` в основное ядро `agent-os`.
3. **Надежность**: Использование локальных моделей как безусловного fallback при отказе API.

---

## 📊 Phase Overview & Roadmap

```mermaid
graph TD
    INFRA01[INFRA-01: Ollama Probing] --> INFRA02[INFRA-02: Local Overlays]
    INFRA02 --> ROUT01[ROUT-01: Hybrid Routing Policy]
    ROUT01 --> CORE01[CORE-01: Sandbox Migration]
    CORE01 --> CORE02[CORE-02: Unified Production CLI]
    CORE02 --> TEST01[TEST-01: Global Hybrid Test Suit]
```

---

## 🛠️ Detailed Task List (WBS)

### Phase 1: Local Foundation (Ollama)

- [ ] **[INFRA-01] Калибровка Ollama Prober**
  - **Goal**: Научить `model_prober.py` проверять локальный Ollama HTTP API (11434).
  - **Input**: `configs/orchestrator/models.yaml` (Local section).
  - **Output**: Обновленный `sandbox/tooling/model_prober.py`.
  - **Verification**: `python3 sandbox/tooling/model_prober.py` показывает пинг локальных Qwen/Gemma.
  
- [ ] **[INFRA-02] Local Health Overlays**
  - **Goal**: Запись состояния локальных моделей в оверлей-конфиг.
  - **Output**: `.agent/runtime/model_ovl.yaml` содержит записи для `ollama/` моделей.
  - **Verification**: Проверить наличие `local: healthy` в YAML.

### Phase 2: Hybrid Routing Policy

- [ ] **[ROUT-01] C1-C2 Local Path**
  - **Goal**: Перенастроить `path-fast.yaml` на использование локальных моделей.
  - **Input**: `configs/registry/workflows/path-fast.yaml`.
  - **Output**: Измененные default-модели для простых воркфлоу.
  - **Verification**: Запуск роутера для тривиальной задачи выбирает Ollama.

- [ ] **[ROUT-02] Global Local Fallback**
  - **Goal**: Установить `MODEL_LOCAL_ROBUST` (Llama 3.1 8b) как финальный `FALLBACK_3` для всех уровней.
  - **Input**: `configs/orchestrator/models.yaml`.
  - **Verification**: Имитация отсутствия интернета — система переключается на Ollama.

### Phase 3: Core Migration (Healing)

- [ ] **[CORE-01] Sandbox-to-Package Migration**
  - **Goal**: Перенос кода из `sandbox/tooling/` в пакет `agent-os`.
  - **Output**: Новые модули в `repos/packages/agent-os/src/agent_os/engine/`.
  - **Verification**: Импорты работают без `sys.path.append("sandbox")`.

- [ ] **[CORE-02] Swarmctl Genius Integration**
  - **Goal**: Интеграция `Swarm Brain` логики (DNA + Semantic + Writeback) прямо в команду `swarmctl run`.
  - **Input**: `repos/packages/agent-os/scripts/swarmctl.py`.
  - **Verification**: Команда `swarmctl run --genius "query"` выполняет все этапы.

---

## 🚦 Execution Strategy
- **Phase 1 & 2** могут выполняться параллельно (Настройка провайдера и политики).
- **Phase 3** является блокирующей для релиза v4.0.
