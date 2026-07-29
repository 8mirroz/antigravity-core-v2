---
name: lm-studio-subagent-delegation
description: Вызов LM Studio моделей для делегации сабагентам. Подход discovered после trial & error — local HTTP endpoints timeout, workaround via execute_code.
---

# LM Studio Subagent Delegation

## When to Use

- Нужно использовать локальную LM Studio модель для subagent задачи
- Требуется тестирование модели перед полным вызовом
- Модель недоступна через стандартный API

## The Problem

Local LM Studio endpoints (`localhost:1234`) не работают через `requests.post()` — timeout после 60+ секунд. Delegate_task использует OpenCode который шлёт через провайдеров.

## Workaround: execute_code

```python
import requests

url = "http://localhost:1234/v1/chat/completions"
payload = {
    "model": "$AGENT_MODEL_FAST",  # resolve alias from configs/orchestrator/models.yaml
    "messages": [{"role": "user", "content": "Your prompt"}],
    "max_tokens": 1000
}

resp = requests.post(url, json=payload, timeout=180)
data = resp.json()
msg = data.get('choices',[{}])[0].get('message',{})
content = msg.get('content','') or msg.get('reasoning_content','')
```

## Preferred Model Aliases

```
$AGENT_MODEL_FAST
$AGENT_MODEL_QUALITY
$AGENT_MODEL_REASONING
$MODEL_LOCAL_MULTIPURPOSE
$MODEL_LOCAL_COMPACT
```

Use aliases only. Actual provider/model strings are defined centrally in `configs/orchestrator/models.yaml`.

## Limitations

- Модель честно признаёт — "не имею доступа к актуальным данным"
- Не имеет tool calls — только генерация текста
- Нужна верификация через web_search/web_extract

## Workflow

1. **Test** — запустить простой промт через execute_code
2. **Verify** — проверить работает ли модель
3. **Delegate** — передать задачу через execute_code с нужным промтом
4. **Validate** — результат требует верификации

## Проверка модели

```python
import requests

def test_lm_studio_model(prompt="What is 1+1? Answer in 1 word."):
    url = "http://localhost:1234/v1/chat/completions"
    payload = {
        "model": "$AGENT_MODEL_FAST",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 50
    }
    resp = requests.post(url, json=payload, timeout=120)
    data = resp.json()
    msg = data.get('choices',[{}])[0].get('message',{})
    return msg.get('content','') or msg.get('reasoning_content','')
```

---

*Created: 2025-04-17 after testing LM Studio delegation workflow*
