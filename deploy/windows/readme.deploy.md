# Despliegue Windows — Portal Experiencia (`dx`)

1. Descomprimir el `.zip` en la carpeta destino (al actualizar, descomprimir encima).
2. Primera vez: copiar `backend\.env.windows.example` a `.env` en la raíz y completar `SECRET_KEY`, `DB_PASSWORD`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS` y `HTTPS`.
3. Doble clic en `setup.bat`.
4. Migraciones (si no se corrieron por VPN):
   `.\.venv\Scripts\python.exe backend\manage.py migrate --noinput`
5. Levantar desde `backend\` (puerto `8003`):
   `..\.venv\Scripts\waitress-serve.exe --listen=127.0.0.1:8003 --threads=4 portal_config.wsgi:application`
6. Salud: `http://127.0.0.1:8003/healthz/`
