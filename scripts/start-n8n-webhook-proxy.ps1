$ErrorActionPreference = 'Stop'
$python = Get-Command py -ErrorAction SilentlyContinue
if (-not $python) {
    throw 'No se encontró el lanzador py de Python. Instala Python 3.'
}
Write-Host 'El proxy solo permite POST /webhook/sefel en localhost:5679.'
Write-Host 'Deja esta ventana abierta mientras uses el túnel. Ctrl+C para detener.'
& $python.Source -3 (Join-Path $PSScriptRoot 'n8n-webhook-proxy.py')
