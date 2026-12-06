# Despliegue Windows ICT — Portal Experiencia de Distribución (`dx`)

## Estructura en el servidor (autocontenida)

Descomprime el `.zip` en la carpeta que prefieras (ej. `dx\`). Todo queda dentro de esa misma carpeta:

```text
dx\
  ├── .venv\              <-- creado por setup.ps1 (aislado)
  ├── .env                <-- copiar desde backend\.env.windows.example con credenciales reales
  ├── backend\
  ├── frontend\dist\
  └── deploy\windows\
```

## Instalacion / actualizacion

1. Descomprimir el `.zip` en la carpeta destino (al actualizar una version, descomprimir encima: `.venv` y `.env` no vienen en el `.zip`, así que se conservan).
2. Si es primera instalacion, copiar `backend\.env.windows.example` a `.env` (en la raiz de esa carpeta) y completar `SECRET_KEY`, `DB_PASSWORD`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` y `HTTPS`.
3. Abrir PowerShell dentro de esa carpeta y ejecutar:

```powershell
powershell -ExecutionPolicy Bypass -File .\deploy\windows\setup.ps1
```

4. Ejecutar migraciones (si no se corrieron por VPN):

```powershell
.\.venv\Scripts\python.exe backend\manage.py migrate --noinput
```

5. Levantar el servidor WSGI desde `backend\` (puerto recomendado `8003`):

```powershell
..\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8003 --threads=4 portal_config.wsgi:application
```

6. Verificar salud local: `http://127.0.0.1:8003/healthz/`.
