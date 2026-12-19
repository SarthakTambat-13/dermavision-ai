# Dr.Derma AI — Security Audit & Certification Report

## 1. Security Controls Verified

| Control | Implementation Location | Verification Evidence | Status |
| :--- | :--- | :--- | :--- |
| **Strict JWT Secret Validation** | `backend/app/config.py` | Rejects missing, placeholder (`CHANGE_ME...`), or `<32`-char `JWT_SECRET_KEY` on startup (`test_suite.py` step 0). | **PASS** |
| **Token Expiration & Tampering** | `backend/app/services/auth_service.py` | Expired HS256 JWT returns HTTP `401` (`test_suite.py` step 12c). | **PASS** |
| **Protected Patient Media** | `backend/app/main.py` (`serve_protected_upload`) | Unauthenticated `/uploads/...` returns `401`; HMAC-signed URL or owner Bearer JWT returns `200`; other patient's JWT returns `403`. | **PASS** |
| **Cross-User Scan/Report Isolation** | `backend/app/routers/scans.py`, `reports.py`, `main.py` | Patient B receives `403` on Patient A's `GET /api/scans/{id}`, `GET /api/reports/{id}/html`, `DELETE /api/scans/{id}`, and `GET /uploads/...`. | **PASS** |
| **Rate Limiting** | `backend/app/main.py`, `config.py` | Sliding-window per-IP limiter (`30/min` auth, `20/min` scans, `180/min` API) returns `429` with `Retry-After` (`test_suite.py` step 12c). | **PASS** |
| **Image MIME & Binary Validation + 413 Cap** | `backend/app/services/storage_service.py`, `routers/scans.py` | Rejects invalid MIME (`image/gif`), corrupt bytes, and `<64px` images (`400`), and streams in `64 KB` chunks aborting `>10 MB` with `413`. | **PASS** |
| **Path Traversal Protection** | `backend/app/main.py`, `storage_service.py` | `Path.resolve().is_relative_to(UPLOADS_DIR.resolve())` blocks `..` traversal (`test_suite.py` step 12c). | **PASS** |
| **CORS & Security Headers** | `backend/app/config.py`, `main.py`, `frontend/nginx.conf` | Strips `*` origins; adds `X-Content-Type-Options: nosniff`, `X-Frame-Options: SAMEORIGIN`, `Referrer-Policy`, and `HSTS` in production. | **PASS** |
| **Production Error & Docs Hardening** | `backend/app/main.py`, `routers/scans.py` | Global exception handler returns generic `500` JSON; `/docs` and `/redoc` disabled when `ENVIRONMENT=production` & `DEBUG=false`. | **PASS** |
| **Secret & Data Hygiene** | `.gitignore`, `.dockerignore` | Excludes `.env`, `*.db`, `backend/uploads/`, `backups/`, `*.zip`, and `orphaned_uploads_audit.csv`. | **PASS** |

## 2. Mandatory Pre-Deployment Action
- Rotate `JWT_SECRET_KEY` and `GROQ_API_KEY` inside production `.env` (never reuse local development keys).
- Terminate TLS (`https://`) at the edge reverse proxy (Nginx/Caddy/ALB) and set `CORS_ORIGINS` to the exact HTTPS origin.
