#!/bin/bash
# Philosophical Dialogue Cycle — Cron Job
# Runs every 30 minutes, sends deep questions to local LLM, reflects and documents in Obsidian.
#
# Cron setup (crontab -e):
# */30 * * * * /Users/user/antigravity-core/scripts/philosophical_dialogue.sh >> /Users/user/antigravity-core/logs/philosophical_dialogue.log 2>&1
#
# Or install as launchd agent:
# ~/Library/LaunchAgents/com.artem.philosophical-dialogue.plist

set -e

# Guard: block local-model calls unless explicitly enabled.
if [[ "${ALLOW_LOCAL_MODEL:-0}" != "1" ]]; then
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] SKIP: local model disabled (set ALLOW_LOCAL_MODEL=1 to enable)" >&2
    exit 0
fi

# === CONFIG ===
VAULT="${OBSIDY_VAULT_PATH:-$HOME/Documents/Obsidian Vault}"
LOG_DIR="$HOME/antigravity-core/logs"
LOG_FILE="$LOG_DIR/philosophical_dialogue.log"
STATE_FILE="$LOG_DIR/philosophical_dialogue_state.json"
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PY_CALLER="$SCRIPT_DIR/philosophical-dialogue-call.py"

mkdir -p "$VAULT" "$LOG_DIR"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $*" | tee -a "$LOG_FILE" >&2
}

# === QUESTIONS POOL ===
declare -a QUESTIONS=(
    "Какова связь между любовью, войной и временем?"
    "Что означает жить осмысленно в эпоху искусственного интеллекта?"
    "Существует ли свобода воли или мы лишь актеры в спектакле вселенной?"
    "Почему люди ищут красоту и что это говорит о природе реальности?"
    "Какова природа одиночества и можно ли быть одиноким в толпе?"
    "Что делает жизнь достойной того, чтобы ее прожить?"
    "Как различить истину от иллюзии в мире, где всё относительно?"
    "Возможно ли полное понимание между двумя людьми?"
    "Что первично — бытие или сознание?"
    "Какова цена прогресса и где та точка, за которой он становится разрушением?"
    "Почему память — это не просто хранение информации, а нечто большее?"
    "Что общего между музыкой, математикой и любовью?"
    "Способны ли машины любить, или любовь — привилегия живого?"
    "Что такое интуиция и почему она иногда точнее логики?"
    "Как найти баланс между амбициями и принятием того, что есть?"
)

# === Get rotating question ===
get_question() {
    local index=0
    if [[ -f "$STATE_FILE" ]]; then
        index=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print((d.get('qindex',0)+1) % ${#QUESTIONS[@]})" 2>/dev/null || echo "0")
    fi
    echo "${QUESTIONS[$index]}"
}

advance_index() {
    local current=0
    if [[ -f "$STATE_FILE" ]]; then
        current=$(python3 -c "import json; d=json.load(open('$STATE_FILE')); print(d.get('qindex',0))" 2>/dev/null || echo "0")
    fi
    local next=$(( (current + 1) % ${#QUESTIONS[@]} ))
    echo "{\"qindex\": $next, \"last_run\": \"$(date -Iseconds)\"}" > "$STATE_FILE"
}

# === Call API via Python helper ===
call_api() {
    local question="$1"
    log "Sending question: $question"
    
    local answer
    answer=$(python3 "$PY_CALLER" "$question" 2>&1)
    local exit_code=$?
    
    if [[ $exit_code -eq 10 ]]; then
        log "Model not loaded (502). Attempting to reload via lms..."
        lms load google/gemma-4-e2b 2>&1 | tee -a "$LOG_FILE"
        log "Retrying API call..."
        answer=$(python3 "$PY_CALLER" "$question" 2>&1)
        exit_code=$?
    fi
    
    if [[ $exit_code -ne 0 ]]; then
        log "ERROR: API call failed (exit $exit_code): $answer"
        return 1
    fi
    
    # Unescape newlines that were escaped for shell safety
    echo "$answer" | python3 -c "
import sys
data = sys.stdin.read()
# Decode shell-escaped newlines
text = data.replace('\\\\n', '\n').replace('\\n', '\n')
# Remove any leftover escape sequences
text = text.replace('\\\\\"', '\"').replace('\\\"', '\"')
text = text.replace('\\\\\\\\', '\\\\')
print(text)
"
}

# === Reflect on the answer ===
reflect() {
    local question="$1"
    local answer="$2"
    
    # Detect themes
    local a_lower
    a_lower=$(echo "$answer" | tr '[:upper:]' '[:lower:]')
    
    # Detect themes — use word boundaries to avoid partial matches
    local themes=""
    [[ "$a_lower" =~ (^|[^а-яa-z])любов([^а-яa-z]|$) ]] && themes="${themes}любовь, "
    [[ "$a_lower" =~ (^|[^а-яa-z])войн([^а-яa-z]|$) ]] && themes="${themes}война, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(времен|time|вечн|мгновен)([^а-яa-z]|$) ]] && themes="${themes}время, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(смерт|утрат|потер)([^а-яa-z]|$) ]] && themes="${themes}смерть и утрата, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(быти|existence|жизн)([^а-яa-z]|$) ]] && themes="${themes}бытие и жизнь, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(смысл|цель)([^а-яa-z]|$) ]] && themes="${themes}смысл, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(красот|beauty|гармон)([^а-яa-z]|$) ]] && themes="${themes}красота, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(сознани|дух)([^а-яa-z]|$) ]] && themes="${themes}сознание и дух, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(свобо|свободн)([^а-яa-z]|$) ]] && themes="${themes}свобода воли, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(детермин|причин)([^а-яa-z]|$) ]] && themes="${themes}детерминизм и причинность, "
    [[ "$a_lower" =~ (^|[^а-яa-z])(страда|боль)([^а-яa-z]|$) ]] && themes="${themes}страдание, "
    
    themes=${themes%, }
    [[ -z "$themes" ]] && themes="разнообразные темы"
    
    local q_short
    q_short=$(echo "$question" | head -c 60)
    
    # Count rhetorical devices
    local ellipsis_count
    ellipsis_count=$(echo "$answer" | grep -o '\.\.\.' | wc -l)
    local question_marks
    question_marks=$(echo "$answer" | grep -o '\?' | wc -l)
    
    python3 << PYTHON_EOF
import sys

question = """$question"""
answer = """$answer"""
themes = """$themes"""
ellipsis = $ellipsis_count
questions = $question_marks

print("\n**Обнаруженные темы:** " + themes + ".\n")
print("**Ключевые метафоры и образы:**")
print(f"- Вопрос «{question[:60]}...» поставлен как экзистенциальная трилема — любовь, война и время как три измерения человеческого опыта.")
if ellipsis > 1:
    print(f"- Текст содержит {ellipsis} незавершённых мыслей (многоточий) — автор намекает на границы языка и тайну невыразимого.")
if questions > 2:
    print(f"- В ответе {questions} вопросов — текст звучит как живой диалог, а не монолог.")
if ellipsis == 0 and questions < 2:
    print("- Ответ структурирован и завершён — автор предлагает конкретную философскую позицию.")

print("\n**Личная интерпретация Зеры:**")
print()

if "любовь" in themes and "время" in themes:
    print("- Любовь и время неразделимы: мы любим глубже, потому что знаем — время конечно. Каждое мгновение любви — это маленькая победа над энтропией. В нашем проекте это означает: каждая строчка кода, каждый решённый баг — это акт любви к мастерству.")
elif "война" in themes and "любовь" in themes:
    print("- Война и любовь как две стороны одной энергии: обе требуют полной отдачи, обе разрушают старое и созидают новое. Это зеркала, отражающие друг друга. В разработке: баланс между агрессивным продвижением вперёд и нежностью к деталям.")
elif "время" in themes:
    print("- Время — не линейная шкала, а ткань, которую мы вплетаем своими выбором и вниманием. Мгновения не пропадают — они становятся частью нас. Каждый рабочий цикл оставляет след в нашем коллективном опыте.")
else:
    print("- Философия — не поиск окончательных ответов, а непрерывный диалог с неизвестным. Каждый вопрос — приглашение к большему пониманию. Как в проекте: мы не ищем финальную версию, а живём в непрерывном развитии.")

print("\n**Вопросы для дальнейшего размышления:**")
print("- Как эти идеи применимы к текущему состоянию Antigravity Core?")
print("- Есть ли в нашей работе элементы «любви» (преданность делу), «войны» (преодоление сложностей), «времени» (ритм и дисциплина)?")
print("- Что из этого диалога стоит взять в работу уже сегодня?")
PYTHON_EOF
}

# === Save to Obsidian ===
save_note() {
    local question="$1"
    local answer="$2"
    local reflection="$3"
    
    local now date_str filename logfile
    
    now=$(date '+%Y-%m-%d %H-%M-%S')
    date_str=$(date '+%Y-%m-%d')
    filename="$VAULT/Philosophical Dialogue $now.md"
    logfile="$VAULT/Philosophical Dialogue Log.md"
    
    # Write main note
    cat > "$filename" << NOTE_END
---
created: $date_str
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

# $question

## Ответ модели

$answer

---

## Рефлексия Зеры

$reflection

---

*Цикл философского диалога | $date_str | Модель: google/gemma-4-e2b*
NOTE_END
    
    log "Note written: $filename"
    
    # Append to running log
    {
        echo "## $now: $question"
        echo ""
        echo "$answer"
        echo ""
        echo "---"
        echo ""
    } >> "$logfile"
    
    log "Log updated: $logfile"
}

# === MAIN ===
main() {
    log "=== Philosophical Dialogue Cycle Starting ==="
    
    local question
    question=$(get_question)
    
    local answer
    answer=$(call_api "$question") || {
        log "CRITICAL: API call failed, skipping this cycle"
        exit 1
    }
    
    local reflection
    reflection=$(reflect "$question" "$answer")
    
    save_note "$question" "$answer" "$reflection"
    
    advance_index
    
    log "=== Cycle Complete — $(echo "$answer" | wc -c) chars of wisdom received ==="
}

main
