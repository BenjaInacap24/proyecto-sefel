$ErrorActionPreference = 'Stop'

$installRoot = Join-Path $env:LOCALAPPDATA 'Programs\SEFEL-n8n'
$userFolder = Join-Path $env:LOCALAPPDATA 'SEFEL\n8n'
$n8nCommand = Join-Path $installRoot 'n8n.cmd'
$nodeDirectory = Get-ChildItem -LiteralPath $installRoot -Directory -Filter 'node-v*-win-x64' |
    Sort-Object Name -Descending |
    Select-Object -First 1

if (-not (Test-Path -LiteralPath $n8nCommand) -or -not $nodeDirectory) {
    throw "No se encuentra n8n/Node en $installRoot. Reinstala la herramienta o revisa el README."
}

New-Item -ItemType Directory -Path $userFolder -Force | Out-Null
$env:N8N_USER_FOLDER = $userFolder
$env:N8N_HOST = '127.0.0.1'
$env:N8N_LISTEN_ADDRESS = '127.0.0.1'
$env:N8N_PORT = '5678'
$env:N8N_PROTOCOL = 'http'
$env:GENERIC_TIMEZONE = 'America/Santiago'
$env:TZ = 'America/Santiago'
$env:N8N_RUNNERS_ENABLED = 'true'
$env:N8N_DIAGNOSTICS_ENABLED = 'false'
$env:N8N_PERSONALIZATION_ENABLED = 'false'
$env:N8N_BLOCK_ENV_ACCESS_IN_NODE = 'true'
$env:PATH = "$($nodeDirectory.FullName);$env:PATH"

Write-Host 'n8n se abrirá solo en este equipo: http://localhost:5678'
Write-Host 'Deja esta ventana abierta mientras uses los workflows. Ctrl+C para detener.'
& $n8nCommand start
