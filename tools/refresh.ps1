# Revisión periódica del índice (Windows). Dos fases; ninguna aplica cambios.
#   1) check_updates.py: comprobación determinista, sin LLM.
#   2) Claude sin interfaz escribe una propuesta en reviews/.
# Permisos de la fase 2: leer, buscar en la web, GitHub en SOLO LECTURA (tools/ghread.py solo hace GET)
# y escribir únicamente dentro de reviews/. No puede instalar nada ni tocar el catálogo.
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
  "[$(Get-Date -Format s)] claude no está en el PATH: solo se ha generado el estado" | Out-File $log -Append -Encoding utf8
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
"[$(Get-Date -Format s)] fin (exit $LASTEXITCODE)" | Out-File $log -Append -Encoding utf8
