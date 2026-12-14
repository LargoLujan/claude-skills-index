# Periodic review of the index (Windows). Two phases; neither applies changes.
#   1) check_updates.py: a deterministic check, no LLM.
#   2) Headless Claude writes a proposal under reviews/.
# Phase 2 permissions: read, search the web, READ-ONLY GitHub (tools/ghread.py can only GET)
# and write only inside reviews/. It cannot install anything or touch the catalog.
$ErrorActionPreference = 'Continue'
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root
$stamp = Get-Date -Format 'yyyy-MM-dd'
$runs = Join-Path $root 'reviews\runs'
New-Item -ItemType Directory -Force -Path $runs | Out-Null
$log = Join-Path $runs "$stamp.log"

"[$(Get-Date -Format s)] check_updates" | Out-File $log -Append -Encoding utf8
python tools\check_updates.py *>> $log

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
  "[$(Get-Date -Format s)] claude is not on PATH: only the status report was generated" | Out-File $log -Append -Encoding utf8
  exit 0
}
$env:CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS = '1800000'
$allowed = @(
  'Read', 'Glob', 'Grep', 'WebSearch', 'WebFetch', 'Agent',
  'Bash(python tools/ghread.py *)', 'Bash(python tools/check_updates.py*)',
  'Edit(reviews/**)', 'Write(reviews/**)'
) -join ','

"[$(Get-Date -Format s)] claude -p" | Out-File $log -Append -Encoding utf8
Get-Content (Join-Path $root 'orchestrator\REFRESH_PROMPT.md') -Raw -Encoding utf8 |
  claude -p --model sonnet --permission-mode dontAsk --permission-prompts none `
    --allowedTools $allowed --output-format json 2>> $log |
  Out-File (Join-Path $runs "$stamp.json") -Encoding utf8
"[$(Get-Date -Format s)] done (exit $LASTEXITCODE)" | Out-File $log -Append -Encoding utf8
