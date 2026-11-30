# Flujo de ramas

Este repositorio usa dos ramas permanentes:

```text
feature/* → develop → main
```

`develop` es la rama de trabajo local e integración. `main` representa producción
y solo recibe promociones desde `develop`.

| Rama | Propósito | Regla |
| --- | --- | --- |
| `feature/<tema>` | Cambio nuevo, corrección o experimento | Sale de `develop` y se integra en `develop`. |
| `develop` | Integración y verificación | Todo cambio llega aquí antes de producción. |
| `main` | Producción | Solo recibe `develop`; no admite commits directos. |

No se mantiene una rama `production` separada. Las diferencias entre ambientes
se controlan con variables de entorno y una imagen versionada.

## Ciclo de trabajo

```bash
git switch develop
git pull --ff-only
git switch -c feature/mi-cambio
# cambios y verificación
git add -A
git commit -m "feat(scope): describe el cambio"

git switch develop
git merge --ff-only feature/mi-cambio
git push origin develop

git switch main
git merge --ff-only develop
git push origin main
```

No se usan ramas por servidor.

## Reglas

- No subir `.env`, credenciales, bases de datos ni archivos generados.
- Ejecutar linters y verificar el build antes de promover a `main`.
- No reescribir el historial de `main`.
- Los secretos y la configuración de AWS viven fuera del repositorio.
