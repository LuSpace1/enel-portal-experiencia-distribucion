$ErrorActionPreference = "Stop"

$AppDir = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
$BackendDir = Join-Path $AppDir "backend"
$VenvDir = Join-Path $AppDir ".venv"
$Py = Join-Path $VenvDir "Scripts\python.exe"

function Test-RealPython($Cmd, $ArgsList) {
    try {
        $Out = & $Cmd @ArgsList -c "import sys; print(sys.executable)" 2>$null
        if ($LASTEXITCODE -eq 0 -and $Out -and ($Out -notmatch "WindowsApps")) {
            return $true
        }
    } catch {}
    return $false
}

if (-not (Test-Path $Py)) {
    Write-Host "==> Creando entorno virtual en $VenvDir"
    if (Test-RealPython "py" @("-3.14")) {
        & py -3.14 -m venv $VenvDir
    } elseif (Test-RealPython "python" @()) {
        & python -m venv $VenvDir
    } elseif (Get-Command uv -ErrorAction SilentlyContinue) {
        & uv venv $VenvDir --python 3.14 --seed
    } else {
        Write-Error "No se encontro Python 3.14 ni uv. Instala Python 3.14 antes de continuar."
        exit 1
    }
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path $Py)) {
        Write-Error "No se pudo crear el entorno virtual en $VenvDir."
        exit 1
    }
}

Write-Host "==> Instalando dependencias desde backend\requirements.txt"
& $Py -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
& $Py -m pip install -r (Join-Path $BackendDir "requirements.txt")
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

$EnvApp = Join-Path $AppDir ".env"
$EnvBackend = Join-Path $BackendDir ".env"
if (-not (Test-Path $EnvApp) -and -not (Test-Path $EnvBackend)) {
    Write-Warning "No se encontro .env en $AppDir ni $BackendDir. Copia backend\.env.windows.example a $EnvApp y completa las credenciales."
    exit 1
}

Write-Host "==> Verificando configuracion Django y conexion a BD"
& $Py (Join-Path $BackendDir "manage.py") check --database default
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "OK: Portal Experiencia Dx listo para ejecutar con waitress-serve."
