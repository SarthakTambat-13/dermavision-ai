# Dr.Derma AI — Production Deployment Guide

## 1. Required Environment Variables (`.env`)
| Variable | Required | Production Value / Notes |
| :--- | :---: | :--- |
| `ENVIRONMENT` | Yes | `production` (disables `/docs`, `/redoc`, verbose 500s; enables HSTS header) |
| `DEBUG` | Yes | `false` |
| `JWT_SECRET_KEY` | Yes | Random >= 32-char secret (`python -c "import secrets; print(secrets.token_urlsafe(48))"`) |
| `CORS_ORIGINS` | Yes | Exact comma-separated HTTPS origin(s), e.g. `https://derma.example.com` (no `*`) |
| `DATABASE_URL` | Optional | Defaults to `sqlite:///.../dermavision.db` (`sqlite:////app/dermavision.db` in Docker) |
| `UPLOAD_URL_EXPIRE_SECONDS` | Optional | Default `3600` (1 hour signed URL TTL) |
| `RATE_LIMIT_ENABLED` | Optional | Default `true` (`AUTH_RATE_LIMIT_PER_MIN=30`, `SCAN_RATE_LIMIT_PER_MIN=20`, `API_RATE_LIMIT_PER_MIN=180`) |
| `GROQ_API_KEY` | Optional | Rotated Groq API key (falls back to offline dermatology KB if omitted) |
| `GROQ_MODEL` | Optional | `openai/gpt-oss-20b` (or available Groq model) |

---

## 2. Pre-Deployment Verification & Backup
```powershell
# 1. Create verified atomic backup of dermavision.db + backend/uploads/
.\.venv\Scripts\python.exe scripts\backup_data.py

# 2. Run environment & test checks
.\check_environment.bat
.\test_backend.bat
```

---

## 3. Docker Compose Deployment (Recommended on Docker Host)
```bash
# Validate compose configuration
docker compose config -q

# Build and launch backend (FastAPI :8000) + frontend (Nginx :80 -> host :5173)
docker compose up -d --build

# Verify health and restart persistence
docker compose ps
curl -f http://127.0.0.1:8000/api/health
docker compose restart
```
- Mount an HTTPS reverse proxy (Caddy/Nginx/Cloudflare/ALB) in front of port `5173` (or set `FRONTEND_PORT=8080` behind TLS).
- `dermavision.db` and `backend/uploads/` are bind-mounted from the host so container restarts preserve all user records and media.

---

## 4. Direct Host Deployment (Windows / Linux)
```bash
# Backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.lock.txt
cd backend
PYTHONPATH=. uvicorn app.main:app --host 127.0.0.1 --port 8000 --proxy-headers --forwarded-allow-ips='127.0.0.1'

# Frontend static build
cd ../frontend
npm ci
npm run build
# Serve frontend/dist/ via Nginx using frontend/nginx.conf directives
```

---

## 5. Disaster Recovery (Backup & Restore)
- **Automated Backup (Task Scheduler / cron)**:
  ```bash
  python scripts/backup_data.py
  ```
- **Verified Restore**:
  ```bash
  python scripts/restore_data.py backups/backup_<UTC_TIMESTAMP>
  ```
  Automatically verifies SHA-256 checksums, runs `PRAGMA integrity_check`, preserves a `.pre_restore_*.db` snapshot, and restores atomically.
