$ErrorActionPreference = "Stop"

$AppDir = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$BackendDir = Join-Path $AppDir "backend"
$VenvDir = Join-Path $AppDir ".venv"
$Py = Join-Path $VenvDir "Scripts\python.exe"

if (-not (Test-Path $Py)) {
    Write-Host "==> Creando entorno virtual en $VenvDir"
    python -m venv $VenvDir
}

Write-Host "==> Instalando dependencias desde backend\requirements.txt"
& $Py -m pip install --upgrade pip
& $Py -m pip install -r (Join-Path $BackendDir "requirements.txt")

$EnvApp = Join-Path $AppDir ".env"
$EnvBackend = Join-Path $BackendDir ".env"
if (-not (Test-Path $EnvApp) -and -not (Test-Path $EnvBackend)) {
    Write-Warning "No se encontro .env en $AppDir ni $BackendDir. Copia backend\.env.windows.example a $EnvApp y completa las credenciales."
    exit 1
}

Write-Host "==> Verificando configuracion Django y conexion a BD"
& $Py (Join-Path $BackendDir "manage.py") check --database default
Write-Host "OK: Portal Experiencia Dx listo para ejecutar con waitress-serve."
