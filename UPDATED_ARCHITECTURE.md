# Dr.Derma AI — Updated System Architecture (v2.0)

## 1. Overview
Dr.Derma AI operates as a decoupled, two-tier web platform with local SQLite persistence, disk-backed encrypted/signed media delivery, and an in-process Computer Vision / MediaPipe inference pipeline. Legacy Streamlit V1 modules have been archived under `legacy_v1_archive/` so only the v2.0 stack can start.

```text
dermavision-ai/
├── backend/                          # FastAPI + SQLAlchemy API & CV/ML Engine
│   ├── app/
│   │   ├── main.py                   # App factory, CORS, security headers, protected /uploads/
│   │   ├── config.py                 # Strict env validation (JWT_SECRET_KEY >= 32 chars, DB, CORS)
│   │   ├── database.py               # SQLAlchemy engine + PRAGMA foreign_keys=ON
│   │   ├── ml/                       # Pluggable ONNX/TorchScript loader + labels + preprocessing
│   │   │   └── models/face_landmarker.task  # MediaPipe 478-landmark model (3.76 MB)
│   │   ├── models/                   # User, PasswordReset, Scan, SkinAnalysis, HairAnalysis, Recommendation, Feedback
│   │   ├── routers/                  # /api/{auth,users,scans,recommendations,chatbot,reports,admin}
│   │   ├── schemas/                  # Pydantic v2 request/response contracts
│   │   └── services/                 # ai_service, auth_service, storage_service, recommendation_service, currency_service, chatbot_service, report_service
│   ├── uploads/                      # Persistent scan photos, heatmaps, profiles (access-controlled)
│   ├── requirements.txt              # V2 runtime dependencies
│   ├── requirements.lock.txt         # Pinned reproducible Python 3.11 environment (79 packages)
│   ├── run.py                        # Uvicorn launcher (--proxy-headers enabled)
│   ├── test_suite.py                 # Isolated 14-check E2E API, security & upload suite
│   └── verify_read_only.py           # Read-only DB, MediaPipe & ML baseline verifier
├── frontend/                         # React 18 + TypeScript + Vite + Tailwind CSS SPA
│   ├── src/
│   │   ├── api.ts                    # Typed REST client + VITE_API_ORIGIN media URL resolver
│   │   ├── context/AuthContext.tsx   # JWT session, user profile, active scan & tab state
│   │   ├── components/               # Navbar, Sidebar, ChatbotDrawer
│   │   └── views/                    # Auth, Dashboard, NewScan, Analysis, Recommendations, Routine, Progress, Reports, Profile, Admin
│   ├── Dockerfile                    # Multi-stage Node 20 build -> Nginx 1.27 Alpine
│   ├── nginx.conf                    # Reverse proxy (/api/, /uploads/) + SPA routing + 55M body limit
│   └── package.json / package-lock.json
├── scripts/
│   ├── backup_data.py                # Atomic sqlite3.backup() + uploads.zip + SHA-256 manifest
│   └── restore_data.py               # Verified restore with pre-restore safety snapshot
├── legacy_v1_archive/                # Archived Streamlit V1 source & locales (non-active)
├── dermavision.db                    # Persistent SQLite database (root)
├── Dockerfile                        # Production Python 3.11 FastAPI container + HEALTHCHECK
├── docker-compose.yml                # Multi-container backend + frontend orchestration
├── .dockerignore                     # Excludes secrets, DBs, uploads, node_modules, .venv, archives
├── .gitignore                        # Excludes .env, *.db, backend/uploads/, backups/, *.zip
└── *.bat                             # Windows launchers & diagnostics (run_all, run_backend, run_frontend, check_environment, test_backend)
```

## 2. Request & Data Flow
1. **Browser -> Nginx / Vite Dev Proxy -> FastAPI**:
   - In development (`run_all.bat`), Vite on `:5173` proxies `/api/*` and `/uploads/*` to FastAPI on `127.0.0.1:8000`.
   - In Docker Compose (`frontend/nginx.conf`), Nginx on `:80` serves the built SPA from `/usr/share/nginx/html` and proxies `/api/*` and `/uploads/*` to `http://dermavision_backend:8000` with `X-Forwarded-Proto` and `client_max_body_size 55m`.
2. **Authentication & Protected Media**:
   - `/api/auth/login` and `/api/auth/register` issue HS256 JWTs signed with `JWT_SECRET_KEY`.
   - Scan responses sign `/uploads/...` URLs with expiring HMAC signatures (`sign_upload_url`) and omit URLs for missing disk files (`media_available=false`, `missing_media=[...]`) to avoid broken image 404s.
3. **Diagnostic Pipeline**:
   - `POST /api/scans/analyze` streams up to 5 angles in 64 KB chunks (`_read_upload_bounded`, 10 MB per-file cap), validates image headers/dimensions via Pillow, saves under `backend/uploads/scans/<patient_id>/scan_<id>/`, runs `MediaPipe FaceLandmarker` + OpenCV heuristic analysis + overlay heatmap generation, and persists atomic SQLAlchemy records.
