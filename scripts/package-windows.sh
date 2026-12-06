#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
OUT_DIR="${ROOT_DIR}/dist-release"
STAGE_DIR="${OUT_DIR}/stage-dx"
ZIP_NAME="${1:-hseq-dx-windows.zip}"

rm -rf "${STAGE_DIR}"
mkdir -p "${STAGE_DIR}" "${OUT_DIR}"

echo "==> Compilando frontend React/Vite"
cd "${ROOT_DIR}/frontend"
npm ci
npm run build

echo "==> Exportando backend/requirements.txt para Windows (Python 3.14)"
cd "${ROOT_DIR}/backend"
uv lock
uv export --no-dev --no-hashes -o "${ROOT_DIR}/backend/requirements.txt"

echo "==> Generando backend/staticfiles/"
DEBUG=True SECRET_KEY=build-only-collectstatic uv run python manage.py collectstatic --noinput

echo "==> Copiando archivos limpios al paquete"
mkdir -p "${STAGE_DIR}/backend" "${STAGE_DIR}/frontend" "${STAGE_DIR}/deploy"
rsync -a \
  --exclude '.venv' \
  --exclude '.pytest_cache' \
  --exclude '.ruff_cache' \
  --exclude '__pycache__' \
  --exclude '*.pyc' \
  --include '.env.example' \
  --include '.env.windows.example' \
  --exclude '.env' \
  --exclude '.env.*' \
  --exclude 'media/' \
  --exclude 'tests/' \
  --exclude 'apps/*/tests/' \
  "${ROOT_DIR}/backend/" "${STAGE_DIR}/backend/"

rsync -a "${ROOT_DIR}/frontend/dist/" "${STAGE_DIR}/frontend/dist/"
rsync -a "${ROOT_DIR}/deploy/" "${STAGE_DIR}/deploy/"
cp "${ROOT_DIR}/setup.bat" "${STAGE_DIR}/setup.bat"

rm -f "${OUT_DIR}/${ZIP_NAME}"
(cd "${STAGE_DIR}" && python3 -m zipfile -c "${OUT_DIR}/${ZIP_NAME}" .)
rm -rf "${STAGE_DIR}"

echo "OK: paquete generado en ${OUT_DIR}/${ZIP_NAME}"
