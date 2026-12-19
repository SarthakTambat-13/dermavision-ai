# Dr.Derma AI — Performance & Scalability Report

## 1. Benchmark Environment
- **Host CPU**: Intel(R) Core(TM) i3-7020U CPU @ 2.30GHz (2 cores / 4 threads)
- **Backend**: Python `3.11.0`, FastAPI `0.168.2`, Uvicorn `0.58.0` (1 worker process), SQLAlchemy `2.1.10`, SQLite (WAL mode)
- **Frontend**: React `18.3.1`, Vite `5.4.21`, TypeScript `5.9.3`

---

## 2. Concurrent User Load Test Results (`perf_load_test.py`)
Each API user iteration executed 3 sequential endpoints (`GET /api/health`, `GET /api/scans`, `GET /api/recommendations/routine`) concurrently across `n` threads:

| Concurrency | Wall Time | Avg 3-Req Latency | P95 3-Req Latency | Backend RSS | Total CPU Time |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **5 users** | `236.1 ms` | `221.4 ms` | `223.8 ms` | `142.5 MB` | `11.70 s` |
| **10 users** | `180.6 ms` | `155.6 ms` | `165.6 ms` | `144.1 MB` | `11.86 s` |
| **25 users** | `442.4 ms` | `370.1 ms` | `397.9 ms` | `148.2 MB` | `12.23 s` |

### Concurrent AI Scan Analysis (`5` simultaneous `POST /api/scans/analyze` uploads)
- **Wall Time**: `9,832.1 ms` (`9.83 s`)
- **Average per Request**: `8,305.2 ms` (`8.31 s`, max `9,829.5 ms`)
- **Single-Image Baseline (`analyze_skin_cv`, 5 runs)**: `[775.5, 806.0, 751.9, 775.4, 993.3] ms`
- **MediaPipe Landmark Extraction**: `127.5 ms` (`1280x720` BGR image)
- **Memory & CPU**: RSS moved `136.0 MB` -> `200.8 MB` (`+64.8 MB` under 5 simultaneous CV pipelines + MediaPipe XNNPACK), CPU delta `20.52 s` across threads (`tracemalloc` after 5 sequential `analyze_skin_cv` calls: `cur=39.90 MB`, `peak=145.95 MB`).

---

## 3. Model Initialization, Memory & Database Query Audit
1. **Singleton Model Reuse**: Verified `_get_face_landmarker() is _get_face_landmarker()` (`True`). `MediaPipe FaceLandmarker` initializes once and is guarded by `_MP_LOCK` instead of reloading per request.
2. **SQLite Concurrent Write Stability**:
   - Before WAL: 25-thread write test failed with `sqlite3.OperationalError: database is locked`.
   - After enabling `PRAGMA journal_mode=WAL`, `PRAGMA synchronous=NORMAL`, and `PRAGMA busy_timeout=30000` in [backend/app/database.py](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/backend/app/database.py): `250/250` concurrent writes succeeded across 25 threads in `759.3 ms` with zero lock errors.
3. **Database Query Plans (`EXPLAIN QUERY PLAN`)**:
   - `SELECT * FROM scans WHERE user_id = 5 ORDER BY created_at DESC`: `SCAN scans` + `USE TEMP B-TREE FOR ORDER BY` (acceptable at `26` rows; add composite index `(user_id, created_at)` when migrating or scaling past thousands of scans).
4. **Frontend Bundle Size (`tsc && vite build`)**:
   - `dist/index.html`: `1.00 kB` (gzip `0.59 kB`)
   - `dist/assets/index-*.css`: `45.73 kB` (gzip `7.92 kB`)
   - `dist/assets/index-*.js`: `278.14 kB` (gzip `72.95 kB`)
