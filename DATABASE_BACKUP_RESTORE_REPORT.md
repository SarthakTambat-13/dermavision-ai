# Dr.Derma AI — Database Backup, Restore & Integrity Report

## 1. Database & Storage Verification
- **Database File**: `dermavision.db` (`13,000,704` bytes)
- **SQLite Pragmas (`backend/app/database.py`)**:
  - `PRAGMA foreign_keys=ON`
  - `PRAGMA journal_mode=WAL` (added to resolve 25-thread concurrent write `database is locked` errors)
  - `PRAGMA synchronous=NORMAL`
  - `PRAGMA busy_timeout=30000`
- **Verified Row Counts & Ownership**:
  - `users`: `9`
  - `scans`: `26` (`0` orphan `user_id` rows)
  - `skin_analysis`: `26` (`0` orphan `scan_id` rows)
  - `hair_analysis`: `26` (`0` orphan `scan_id` rows)
  - `recommendations`: `108`
- **25-Thread Concurrency Test**: Passed (`250/250` concurrent writes in `759.3 ms` on a WAL copy of `dermavision.db`).

---

## 2. Scan 21 & Unreferenced Uploads Status
- **Scan 21 (`DRM-976F2ABC`)**: Database rows preserved; 6 referenced files on disk are absent across all project folders and archives. API returns `media_available=False`, `missing_media=['front', 'left', 'right', 'hairline', 'top_scalp', 'heatmap']`, and `media_unavailable_message` with `None` image URLs (zero fabricated media, zero 404s).
- **116 Orphaned Disk Files**: Cataloged in [orphaned_uploads_audit.csv](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/orphaned_uploads_audit.csv) with SHA-256 hashes and DB cross-references; none automatically deleted.

---

## 3. Migration Strategy
- Current schema uses SQLAlchemy `Base.metadata.create_all(bind=engine)` (`backend/app/main.py`) preserving the original Streamlit-era `dermavision.db` tables without destructive changes.
- Before introducing future additive column/table migrations, adopt Alembic (`alembic init`) pointing `sqlalchemy.url` to `DATABASE_URL` and always take a verified snapshot via `scripts/backup_data.py` first.

---

## 4. Backup & Restore Verification
- **Backup Tool**: [scripts/backup_data.py](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/scripts/backup_data.py) — performs online `sqlite3.Connection.backup()`, validates `PRAGMA integrity_check == 'ok'`, archives `backend/uploads/` into `uploads.zip`, and writes SHA-256 checksums to `manifest.json`.
- **Restore Tool**: [scripts/restore_data.py](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/scripts/restore_data.py) — verifies SHA-256 checksums and `PRAGMA integrity_check` before restore, saves a `.pre_restore_<UTC>.db` safety snapshot, and prevents Zip-Slip path traversal.
- **Roundtrip Verification Result**: Created verified backup bundle and restored onto an isolated temp directory (`integrity=ok`, `users=9`, `scans=26`, `restored_files=216`).
