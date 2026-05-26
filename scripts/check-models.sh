#!/bin/bash

# Verify active Neo Ollama models.

set -u

SYSTEM_OLLAMA_MODELS="/usr/share/ollama/.ollama/models"
if [ -z "${OLLAMA_MODELS:-}" ] && [ -d "$SYSTEM_OLLAMA_MODELS" ]; then
    export OLLAMA_MODELS="$SYSTEM_OLLAMA_MODELS"
fi

MODELS=(
  "neo-light:latest|120"
  "neo:latest|180"
)

echo "[offline] local Ollama model store: ${OLLAMA_MODELS:-default}"
ollama list
echo ""

for entry in "${MODELS[@]}"; do
    model="${entry%%|*}"
    timeout="${entry##*|}"

    if ollama list 2>/dev/null | awk '{print $1}' | grep -Fxq "$model"; then
        echo "[offline:ok] $model"
    else
        echo "[offline:missing] $model"
        continue
    fi

    echo "[online:test] $model timeout=${timeout}s"
    start=$(date +%s)
    out=$(curl --max-time "$timeout" -sS http://127.0.0.1:11434/api/generate \
        -d "{\"model\":\"$model\",\"prompt\":\"Reply with OK.\",\"stream\":false,\"options\":{\"num_predict\":2,\"num_ctx\":512,\"temperature\":0},\"keep_alive\":0}" 2>&1)
    status=$?
    elapsed=$(($(date +%s) - start))

    if [ "$status" -eq 0 ]; then
        printf '%s\n' "$out" | python3 -c 'import json,sys; data=json.load(sys.stdin); print("[online:ok] elapsed_s=" + sys.argv[1] + " response=" + repr(data.get("response", "")))' "$elapsed" \
            || echo "[online:parse-fail] elapsed_s=$elapsed raw=$out"
    else
        echo "[online:fail] elapsed_s=$elapsed curl_status=$status output=$out"
    fi

    curl -s http://127.0.0.1:11434/api/generate \
        -d "{\"model\":\"$model\",\"prompt\":\"\",\"stream\":false,\"keep_alive\":0}" >/dev/null || true
    sleep 3
done

echo ""
echo "[loaded]"
ollama ps || true
