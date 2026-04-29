# Fractal Swarm V3.0 (Hardened)

**Category:** Architecture / Governance  
**Status:** Validated  
**Compliance:** WORKSPACE_OPS v2.0  

---

## 🧩 Overview

Фрактальный рой версии 3.0 — это эволюция мультиагентного управления, где во главу угла поставлены детерминизм и изоляция. Вместо хаотичного выполнения задач, каждый агент действует в рамках строгого "контракта роли", а любые изменения проходят через автоматический аудит дрейфа.

## 🛡️ Core Rules (The Gates)

1. **Gate: Role Enforcement**
   - Каждый агент при запуске получает конфигурацию из `configs/orchestrator/role_contracts/`.
   - Попытка выполнить действие вне `responsibilities` блокируется платформой.

2. **Gate: Drift Validation (The Auditor)**
   - После завершения работы (`success`), но до слияния (`merge`), запускается `DriftValidatorNode`.
   - Проверка: соответствуют ли изменения правилам `01_WORKSPACE_OPS.md` (пути, структура, стандарты).

3. **Gate: Concurrency Control**
   - Установлены жесткие лимиты на количество параллельных агентов для разных ролей (Architect: 1, Reviewer: 2, Engineer: 3).

## 🚀 Implementation Logic

```yaml
mission:
  decomposition: fractal_sdd
  governance:
    drift_validator: enabled
    auto_rollback: disabled # manual review required by default
    evidence_loop: required
```

## ⚠️ Anti-Patterns (Avoid)

- **Skip-Audit**: "Быстрые фиксы" без дрейф-валидации.
- **Role-Bleed**: Когда Engineer пытается изменить `router.yaml` без эскалации к Architect.

---

*Captured: 2026-04-14 | Source: Antigravity-Core v3 Evolution*
