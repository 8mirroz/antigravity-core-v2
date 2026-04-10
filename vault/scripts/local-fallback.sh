#!/bin/bash
# Zera Local Fallback — Switch to Ollama when API unavailable
VAULT="$HOME/antigravity-vault"

check_ollama() {
    if curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
        echo "✅ Ollama: OK ($(curl -s http://localhost:11434/api/tags | python3 -c "import json,sys; print(len(json.load(sys.stdin).get('models',[])))" 2>/dev/null || echo "?") models)"
        return 0
    else
        echo "❌ Ollama: Not running"
        return 1
    fi
}

check_openrouter() {
    if [ -n "$OPENROUTER_API_KEY" ]; then
        code=$(curl -s -o /dev/null -w "%{http_code}" "https://openrouter.ai/api/v1/auth/key" -H "Authorization: Bearer $OPENROUTER_API_KEY" 2>/dev/null)
        if [ "$code" = "200" ]; then
            echo "✅ OpenRouter: OK (HTTP $code)"
            return 0
        else
            echo "⚠️  OpenRouter: Failed (HTTP $code)"
            return 1
        fi
    else
        echo "❌ OpenRouter: No API key"
        return 1
    fi
}

echo "=== Zera Fallback Status ==="
echo ""
check_openrouter
check_ollama

echo ""
if ! check_openrouter 2>/dev/null; then
    if check_ollama 2>/dev/null; then
        echo "⚠️  API unavailable — using Ollama fallback"
        echo "Primary model: qwen3-main:8b (local)"
        echo "Zera can operate offline with local models"
    else
        echo "❌ Both API and Ollama unavailable"
        echo "Zera: limited functionality (file read only)"
    fi
else
    echo "✅ API available — using primary model"
    echo "Primary model: qwen/qwen3-235b-a22b (OpenRouter)"
    echo "Ollama standby as fallback"
fi
