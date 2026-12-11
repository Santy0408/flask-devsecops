# flask-devsecops

App Flask con base de datos SQLite (contador de visitas) desplegada en el VPS **sauron** en `https://app.macki4all.es` mediante un pipeline **DevSecOps** de GitHub Actions. **Caddy** (`caddy/`) es el proxy inverso con HTTPS automático (Let's Encrypt) delante de la app.

## Pipeline (`.github/workflows/ci-cd.yml`)

```mermaid
flowchart LR
  L["lint<br/>Ruff + Bandit + Hadolint"] --> T["test<br/>pytest"] --> B["build<br/>imagen a GHCR"] --> S["scan<br/>Trivy CRITICAL"] --> D["deploy<br/>SSH + compose + /health"]
```

- Se ejecuta en cada `push` a `main` y en cada pull request; `deploy` solo en `push` a `main`.
- Etapas encadenadas con `needs`: si una falla, las siguientes no se ejecutan.
- Imagen: `ghcr.io/santy0408/flask-devsecops`, con la etiqueta del SHA del commit y `latest`.
- Permisos mínimos: `contents: read` global; `packages: write` solo en `build`.
- Secrets: `SSH_KEY`, `SSH_HOST`, `SSH_USER` y `SSH_KNOWN_HOSTS`. Ninguna clave en el código.

## Local

```bash
pip install -r requirements-dev.txt
ruff check . && pytest -v
docker compose up -d --build
```
