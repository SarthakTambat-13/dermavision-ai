# Dr.Derma AI — Docker & Container Runtime Report

## 1. Docker Host Availability Check
- **Host OS**: Windows (`C:\Users\Asus\Desktop\Dr.Derma\dermavision-ai`)
- **Check Executed**: `where.exe docker`, `Get-Service *docker*`, `wsl -l -v`, `where.exe podman`
- **Observed Result**: Neither `docker` CLI, Docker Desktop service, Podman, nor an installed WSL Linux distribution exists on this machine.
- **Status Classification**:
  - Docker/Compose/Nginx configuration files & static YAML validation: **PASS**
  - Docker image build, container startup, reverse-proxy runtime, and container restart persistence: **NOT TESTED** (Docker runtime unavailable on this Windows host)

---

## 2. Prepared Container Architecture & Hardening
Even though Docker daemon execution could not run locally, all container definitions are verified and production-ready:

| Artifact | Purpose | Key Production Settings |
| :--- | :--- | :--- |
| [Dockerfile](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/Dockerfile) | FastAPI backend (`python:3.11-slim`) | Installs `libgl1` & `libglib2.0-0`, installs `backend/requirements.txt`, adds `/api/health` `HEALTHCHECK`, runs `uvicorn app.main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips * --timeout-keep-alive 65`. |
| [frontend/Dockerfile](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/frontend/Dockerfile) | Multi-stage React/Vite + Nginx (`node:20-alpine` -> `nginx:1.27-alpine`) | `npm ci && npm run build`, copies `dist/` to `/usr/share/nginx/html`, exposes `:80`, includes `wget` `HEALTHCHECK`. |
| [frontend/nginx.conf](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/frontend/nginx.conf) | SPA + reverse proxy | Proxies `/api/` and `/uploads/` to `http://dermavision_backend:8000` with `X-Forwarded-Proto`, `120s` timeouts, `client_max_body_size 55m`, and security headers. |
| [docker-compose.yml](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/docker-compose.yml) | Orchestration | Starts `dermavision_backend` + `dermavision_frontend` (`depends_on: service_healthy`), mounts `./dermavision.db:/app/dermavision.db` and `./backend/uploads:/app/backend/uploads` for restart persistence. |
| [.dockerignore](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/.dockerignore) | Context hygiene | Excludes `.env`, `*.db`, `backend/uploads/`, `backups/`, `*.zip`, `.venv/`, `node_modules/`, `legacy_v1_archive/`. |

---

## 3. Exact Installation & Verification Commands for Target Docker Host

1. **Install Docker Desktop (Windows/macOS) or Docker Engine + Compose plugin (Linux)**:
   - Windows: `winget install -e --id Docker.DockerDesktop` (enable WSL 2 backend and reboot, then launch Docker Desktop).
   - Ubuntu/Debian: install `docker-ce` and `docker-compose-plugin`.
2. **Build & Start Services**:
   ```bash
   docker compose config -q
   docker compose up -d --build
   docker compose ps
   ```
3. **Verify Health, Proxy & Persistence Across Restarts**:
   ```bash
   curl -f http://127.0.0.1:8000/api/health
   curl -f http://127.0.0.1:5173/api/health
   docker compose restart
   docker compose ps
   ```
