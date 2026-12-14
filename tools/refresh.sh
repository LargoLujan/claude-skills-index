#!/usr/bin/env bash
# Revisión periódica del índice (Linux/macOS). Mismas dos fases y mismos permisos que refresh.ps1.
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root" || exit 1
stamp="$(date +%F)"
mkdir -p reviews/runs
log="reviews/runs/$stamp.log"

echo "[$(date -Iseconds)] check_updates" >> "$log"
python3 tools/check_updates.py >> "$log" 2>&1

if ! command -v claude >/dev/null 2>&1; then
  echo "[$(date -Iseconds)] claude no está en el PATH: solo se ha generado el estado" >> "$log"
  exit 0
fi
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=1800000
allowed='Read,Glob,Grep,WebSearch,WebFetch,Agent,Bash(python3 tools/ghread.py *),Bash(python tools/ghread.py *),Bash(python3 tools/check_updates.py*),Edit(reviews/**),Write(reviews/**)'

echo "[$(date -Iseconds)] claude -p" >> "$log"
claude -p --model sonnet --permission-mode dontAsk --permission-prompts none --allowedTools "$allowed" --output-format json \
  < orchestrator/REFRESH_PROMPT.md > "reviews/runs/$stamp.json" 2>> "$log"
echo "[$(date -Iseconds)] fin (exit $?)" >> "$log"
