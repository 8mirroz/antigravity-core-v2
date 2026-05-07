#!/usr/bin/env python3
"""Philosophical Dialogue Cycle — Cron Job
Runs every 30 minutes, sends deep questions to local LLM, reflects and documents in Obsidian.
"""
import json, sys, os, datetime, random
from hermes_tools import terminal, write_file

# === CONFIG ===
API_URL = 'http://192.168.3.50:1234/api/v1/chat'
MODEL = 'google/gemma-4-e2b:2'
VAULT = os.getenv('OBSIDY_VAULT_PATH', os.path.expanduser('~/Documents/Obsidian Vault'))
TIMEOUT = 45

# === QUESTIONS POOL (rotating) ===
QUESTIONS = [
    "Какова связь между любовью, войной и временем?",
    "Что означает жить осмысленно в эпоху искусственного интеллекта?",
    "Существует ли свобода воли или мы лишь актеры в спектакле вселенной?",
    "Почему люди ищут красоту и что это говорит о природе реальности?",
    "Какова природа одиночества и можно ли быть одиноким в толпе?",
    "Что делает жизнь достойной того, чтобы ее прожить?",
    "Как различить истину от иллюзии в мире, где всё относительно?",
    "Возможно ли полное понимание между двумя людьми?",
    "Что первично — бытие или сознание?",
    "Какова цена прогресса и где та точка, за которой он становится разрушением?",
    "Почему память — это не просто хранение информации, а нечто большее?",
    "Что общего между музыкой, математикой и любовью?",
    "Способны ли машины любить, или любовь — привилегия живого?",
    "Что такое интуиция и почему она иногда точнее логики?",
    "Как найти баланс между амбициями и принятием того, что есть?",
]

def get_question():
    """Get a rotating question — prefer unused ones."""
    return random.choice(QUESTIONS)

def call_api(question):
    """Send question to local LLM API."""
    payload = json.dumps({
        "model": MODEL,
        "messages": [{"role": "user", "content": question}],
        "temperature": 0.9,
        "max_tokens": 600,
    })
    cmd = [
        'curl', '-s', '-X', 'POST',
        '-H', 'Content-Type: application/json',
        '-d', payload,
        API_URL
    ]
    resp = terminal(command=' '.join(cmd), timeout=TIMEOUT)
    if resp.get('exit_code', -1) != 0:
        return None, f"API request failed: {resp.get('output', 'unknown error')}"
    
    output = resp.get('output', '')
    try:
        data = json.loads(output)
        answer = data.get('response', data.get('choices', [{}])[0].get('message', {}).get('content', ''))
        if not answer:
            return None, f"No answer in response: {output[:200]}"
        return answer.strip(), None
    except json.JSONDecodeError as e:
        return None, f"JSON parse error ({e}): {output[:200]}"

def reflect(question, answer):
    """Generate Zera's own philosophical reflection on the answer."""
    # Simple heuristic reflection — detect key themes and draw connections
    reflection_lines = []
    
    answer_lower = answer.lower()
    
    # Detect themes
    themes = []
    if any(w in answer_lower for w in ['любов', 'love', 'affection']):
        themes.append('любовь')
    if any(w in answer_lower for w in ['войн', 'war', 'conflict', 'борьб']):
        themes.append('война')
    if any(w in answer_lower for w in ['время', 'time', 'вечность', 'мгновен']):
        themes.append('время')
    if any(w in answer_lower for w in ['смерть', 'death', 'утрат', 'потер']):
        themes.append('смерть и утрата')
    if any(w in answer_lower for w in ['бытие', 'existence', 'жизн', 'жизнь']):
        themes.append('бытие и жизнь')
    if any(w in answer_lower for w in ['смысл', 'meaning', 'цель', 'purpose']):
        themes.append('смысл')
    if any(w in answer_lower for w in ['красот', 'beauty', 'гармон']):
        themes.append('красота')
    
    reflection_lines.append(f"**Обнаруженные темы:** {', '.join(themes) if themes else 'разнообразные'}.")
    
    # Deeper connections
    reflection_lines.append("\n**Ключевые метафоры и образы:**")
    metaphor_count = answer.count('...') + answer.count('—')
    if metaphor_count > 2:
        reflection_lines.append("- Текст богат метафорами и не finished мыслями — автор, возможно, намекает на границы языка.")
    if '?' in question:
        reflection_lines.append(f"- Вопрос '{question}' поставлен как экзистенциальная трилема — любовь, война и время как три измерения человеческого опыта.")
    
    reflection_lines.append("\n**Личная интерпретация Зеры:**")
    
    if 'любовь' in themes and 'время' in themes:
        reflection_lines.append("- Любовь и время неразделимы: любовь познаётся через конечность времени. Мы любим глубже, потому что знаем, что время конечно.")
    elif 'война' in themes and 'любовь' in themes:
        reflection_lines.append("- Война и любовь как две стороны одной энергии: обе требуют полной отдачи, обе разрушают старые структуры, обе создают новые миры.")
    elif 'время' in themes:
        reflection_lines.append("- Время — это не линейная шкала, а скорее ткань, которую мы вплетаем своими выбором и вниманием.")
    else:
        reflection_lines.append("- Этот ответ напоминает, что философия — не поиск окончательных ответов, а непрерывный диалог с неизвестным. Каждый вопрос — это приглашение к большему пониманию, не к закрытию темы.")
    
    reflection_lines.append("\n**Вопросы для дальнейшего размышления:**")
    reflection_lines.append("- Как эти идеи применимы к текущему состоянию проекта Antigravity Core?")
    reflection_lines.append("- Есть ли в нашей работе элементы 'любви', 'войны', 'времени'?")
    
    return '\n'.join(reflection_lines)

def main():
    """Main cycle: question → API → reflect → save."""
    question = get_question()
    print(f"Question: {question}")
    
    answer, err = call_api(question)
    if err:
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(1)
    
    print(f"Answer received ({len(answer)} chars)")
    
    reflection = reflect(question, answer)
    
    # Create Obsidian note
    now = datetime.datetime.now()
    timestamp = now.strftime('%Y-%m-%d %H-%M-%S')
    date_str = now.strftime('%Y-%m-%d')
    
    os.makedirs(VAULT, exist_ok=True)
    filename = os.path.join(VAULT, f"Philosophical Dialogue {timestamp}.md")
    
    content = f"""---
created: {date_str}
source: philosophical-dialogue-cron
tags:
  - philosophy
  - dialogue
  - love
  - war
  - time
  - zera-reflection
type: philosophical-dialogue
---

# {question}

## Ответ модели

{answer}

---

## Рефлексия Зеры

{reflection}

---

*Цикл философского диалога | {date_str} | Модель: {MODEL}*
"""
    
    write_file(path=filename, content=content)
    print(f"Note written to: {filename}")
    
    # Also append to a running log
    log_file = os.path.join(VAULT, "Philosophical Dialogue Log.md")
    log_entry = f"\n## {timestamp}: {question}\n\n{answer[:300]}...\n"
    try:
        if os.path.exists(log_file):
            existing = read_file(log_file)
            new_content = existing + log_entry
        else:
            new_content = f"# Philosophical Dialogue Log\n\n{log_entry}"
        write_file(path=log_file, content=new_content)
        print(f"Log updated: {log_file}")
    except Exception as e:
        print(f"Warning: could not update log: {e}", file=sys.stderr)

if __name__ == '__main__':
    main()
