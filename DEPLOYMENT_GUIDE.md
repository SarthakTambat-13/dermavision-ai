# Dr.Derma AI — Production Deployment & Operations Guide

## 1. Prerequisites
- **Local Windows Host**: Python `3.11+` (`.venv`), Node.js `18+` LTS (`npm`).
- **Containerized Deployment**: Docker Engine + Docker Compose v2 (`docker compose`).
- **HTTPS Reverse Proxy** (recommended for internet-facing deployments): Nginx, Caddy, Traefik, or cloud load balancer terminating TLS (`https://`).

---

## 2. Environment Configuration (`.env`)
Copy `.env.example` to `.env` and configure production values:
```env
ENVIRONMENT=production
DEBUG=false

# Generate a fresh 64-char secret:
#   python -c "import secrets; print(secrets.token_urlsafe(48))"
JWT_SECRET_KEY=<YOUR_UNIQUE_RANDOM_SECRET_MIN_32_CHARS>
UPLOAD_URL_EXPIRE_SECONDS=3600

# Exact allowed frontend origins (comma-separated, never '*')
CORS_ORIGINS=https://derma.example.com

# Optional Groq Cloud LLM key (leave empty for offline dermatology KB)
GROQ_API_KEY=<YOUR_ROTATED_GROQ_KEY>
GROQ_MODEL=openai/gpt-oss-20b
```

---

## 3. Running Locally on Windows
1. **Verify environment**: Run `check_environment.bat`
2. **Run backend tests**: Run `test_backend.bat`
3. **Start Backend & Frontend**: Run `run_all.bat`
   - Frontend: `http://localhost:5173`
   - Backend API: `http://127.0.0.1:8000` (Swagger: `http://127.0.0.1:8000/docs`)

---

## 4. Deploying with Docker & Docker Compose
Ensure `dermavision.db` and `backend/uploads/` exist on the host before starting so Docker mounts them persistently:
```bash
# Build and start backend + frontend containers
docker compose up -d --build

# Check container health and logs
docker compose ps
docker compose logs -f dermavision_backend dermavision_frontend

# Verify API health
curl -f http://127.0.0.1:8000/api/health

# Verify restart persistence
docker compose restart
```
- `dermavision_frontend` (Nginx) listens on `${FRONTEND_PORT:-5173}:80` and reverse-proxies `/api/` and `/uploads/` to `dermavision_backend:8000` with `client_max_body_size 55m`.
- `dermavision_backend` mounts `./dermavision.db:/app/dermavision.db` and `./backend/uploads:/app/backend/uploads`.

---

## 5. Direct Host Deployment (Without Docker)
1. **Backend**:
   ```bash
   python3.11 -m venv .venv
   source .venv/bin/activate
   pip install -r backend/requirements.lock.txt
   cd backend
   PYTHONPATH=. uvicorn app.main:app --host 127.0.0.1 --port 8000 --proxy-headers --forwarded-allow-ips='127.0.0.1'
   ```
2. **Frontend**:
   ```bash
   cd frontend
   npm ci
   npm run build
   ```
   Serve `frontend/dist/` via Nginx/Caddy and proxy `/api/` and `/uploads/` to `http://127.0.0.1:8000` (see `frontend/nginx.conf` for exact directives).

---

## 6. Database & Media Backup / Restore
- **Create verified atomic backup** (writes to `backups/backup_<UTC>/` with SHA-256 `manifest.json`):
  ```bash
  python scripts/backup_data.py
  ```
- **Restore from backup** (verifies checksums & `PRAGMA integrity_check`, creates `.pre_restore_*.db` snapshot):
  ```bash
  python scripts/restore_data.py backups/backup_<UTC>
  ```
