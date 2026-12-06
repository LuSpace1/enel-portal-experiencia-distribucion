# Despliegue Windows ICT — Portal Experiencia de Distribución (`dx`)

## Estructura recomendada en el servidor

```text
<CARPETA_BASE>\dx\
  ├── app\        <-- descomprimir aqui el .zip
  ├── .venv\      <-- entorno virtual Python 3.14 aislado
  ├── .env        <-- copiar desde app\backend\.env.windows.example con credenciales reales
  └── logs\
```

## Instalacion / actualizacion

1. Descomprimir el `.zip` dentro de `app\`.
2. Si es primera instalacion, copiar `app\backend\.env.windows.example` a `.env` (en la carpeta padre de `app\`) y completar `SECRET_KEY`, `DB_PASSWORD`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` y `HTTPS`.
3. Ejecutar desde `app\`:

```powershell
powershell -ExecutionPolicy Bypass -File .\deploy\windows\setup.ps1
```

4. Ejecutar migraciones (si no se corrieron por VPN):

```powershell
..\.venv\Scripts\python.exe backend\manage.py migrate --noinput
```

5. Levantar el servidor WSGI desde `app\backend\` (puerto recomendado `8003`):

```powershell
..\..\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8003 --threads=4 portal_config.wsgi:application
```

6. Verificar salud local: `http://127.0.0.1:8003/healthz/`.
