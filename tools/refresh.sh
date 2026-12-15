#!/usr/bin/env bash
# Periodic review of the index (Linux/macOS). Same two phases and permissions as refresh.ps1: phase 2 runs
# restricted, without your own settings, agents or MCP servers, and may only write under reviews/.
root="$(cd "$(dirname "$0")/.." && pwd)"
cd "$root" || exit 1
stamp="$(date +%F)"
mkdir -p reviews/runs
log="reviews/runs/$stamp.log"

echo "[$(date -Iseconds)] check_updates" >> "$log"
python3 tools/check_updates.py >> "$log" 2>&1

if ! command -v claude >/dev/null 2>&1; then
  echo "[$(date -Iseconds)] claude is not on PATH: only the status report was generated" >> "$log"
  exit 0
fi
export CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=1800000
tools='Read,Glob,Grep,WebSearch,WebFetch,Agent,Bash,Edit,Write'
allowed='Read,Glob,Grep,WebSearch,WebFetch,Agent,Bash(python3 tools/ghread.py *),Bash(python tools/ghread.py *),Bash(python3 tools/check_updates.py*),Bash(python tools/check_updates.py*),Edit(reviews/**)'

echo "[$(date -Iseconds)] claude -p" >> "$log"
claude -p --model sonnet --restricted --strict-mcp-config --tools "$tools" \
  --permission-mode dontAsk --permission-prompts none --allowedTools "$allowed" --output-format json \
  < orchestrator/REFRESH_PROMPT.md > "reviews/runs/$stamp.json" 2>> "$log"
code=$?   # before anything else runs: the $(date) below would reset it
echo "[$(date -Iseconds)] done (exit $code)" >> "$log"
