# Entrega · CI/CD DevSecOps con GitHub Actions

**Alumno:** Santiago Fernández Sepúlveda · **Módulo:** S&S&S, CFGS ASIR

App Flask (con base de datos SQLite) desplegada en el VPS **sauron** (Debian 13) en `https://app.macki4all.es`, detrás de **Caddy** (proxy inverso con HTTPS automático de Let's Encrypt). Cada cambio en `main` pasa por 5 etapas encadenadas con `needs`:

```mermaid
flowchart LR
  L["lint<br/>Ruff + Bandit + Hadolint"] --> T["test<br/>pytest"] --> B["build<br/>imagen a GHCR"] --> S["scan<br/>Trivy CRITICAL"] --> D["deploy<br/>SSH + compose + /health"]
```

| Etapa | Qué hace | Herramientas |
|---|---|---|
| lint | Calidad y seguridad del código y del Dockerfile | Ruff, **Bandit** (SAST), **Hadolint** |
| test | Pruebas automáticas | pytest (2 pruebas) |
| build | Construye y publica la imagen con las etiquetas `SHA` y `latest` | Docker Buildx, GHCR |
| scan | Vulnerabilidades de la imagen publicada; falla con `CRITICAL` | **Trivy** |
| deploy | Solo en push a `main`: SSH al VPS, `docker compose pull` y `up -d`, y `curl` a `/health` | OpenSSH, Docker Compose |

**Seguridad del workflow:** `permissions: contents: read` global y `packages: write` solo en `build`; la clave SSH, el host, el usuario y la huella del servidor son *secrets* (`SSH_KEY`, `SSH_HOST`, `SSH_USER`, `SSH_KNOWN_HOSTS`); sin `continue-on-error`, `|| true` ni `exit-code: 0`.

## 1. Repositorio y copia en Drive

- Repositorio: https://github.com/Santy0408/flask-devsecops
- Copia en Drive (carpeta de exámenes): workflow `.github/workflows/ci-cd.yml`, `docs/capturas/` y este `entrega.md`.

## 2. Última ejecución en verde

- Ejecuciones en verde de `main`: https://github.com/Santy0408/flask-devsecops/actions/workflows/ci-cd.yml?query=branch%3Amain+is%3Asuccess
- Ejecución #5 (arreglo tras el fallo provocado): https://github.com/Santy0408/flask-devsecops/actions/runs/48766819072

![Historial de ejecuciones](docs/capturas/01-lista-ejecuciones.png)

## 3. Imagen en GHCR

- Paquete: https://github.com/Santy0408/flask-devsecops/pkgs/container/flask-devsecops
- Imagen con la etiqueta del SHA del commit: `ghcr.io/santy0408/flask-devsecops:122c0efe4b18a3f0d37e7552452136a4d8aa1e9c` (y `latest`)

La app muestra en `/health` el SHA que está en producción:

![/health con el SHA del commit](docs/capturas/04-health.png)

![App en https://app.macki4all.es](docs/capturas/05-app.png)

![Caddy delante de la app (Via: 1.1 Caddy)](docs/capturas/06-caddy-https.png)

## 4. Prueba de despliegue

Cambio pedido por la profesora: _pendiente (se hace durante el examen)_.

- Antes: _captura pendiente_
- Después: _captura pendiente_

## 5. Prueba de que el pipeline frena

Se subió a propósito un `import json` sin usar (error **F401** de Ruff). La etapa **lint** falla y **test, build, scan y deploy no se ejecutan**: nada roto llega a producción.

- Ejecución en rojo (#4): https://github.com/Santy0408/flask-devsecops/actions/runs/48766713473

![Ejecución en rojo: deploy sin ejecutarse](docs/capturas/02-rojo-lint.png)

![Log de Ruff con el error F401](docs/capturas/02b-rojo-ruff-log.png)

Arreglo (se quita el import) y vuelta a verde (#5): https://github.com/Santy0408/flask-devsecops/actions/runs/48766819072

![Arreglo en verde](docs/capturas/03-verde-arreglo.png)
