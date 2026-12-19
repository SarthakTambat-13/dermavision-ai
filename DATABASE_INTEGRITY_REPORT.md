# Dr.Derma AI — Database & Media Integrity Report

## 1. Database Preservation Summary
- **Database File**: `dermavision.db` (`13,000,704` bytes)
- **Foreign Keys**: Enforced at SQLite connection time (`PRAGMA foreign_keys=ON` in `backend/app/database.py`).
- **Pre-Repair Backup**: Saved before any workspace changes (`dermavision_backup_before_repair.db`).
- **Row Counts Verified**:
  - `users`: `9` (6 original SHA-256 salted accounts + 3 bcrypt `$2b$` accounts)
  - `scans`: `26` (0 orphaned `user_id` rows)
  - `skin_analysis`: `26` (0 orphaned `scan_id` rows)
  - `hair_analysis`: `26` (0 orphaned `scan_id` rows)
  - `recommendations`: `108`
  - `password_resets`: `2`
  - `feedback`: `0`

---

## 2. Media & Path Integrity Findings

### Issue 1: Missing Scan 34 Media (`DRM-4021D93C`, `scan_28`) — RESOLVED
- **Severity**: High
- **Files**: `backend/uploads/scans/DRM-4021D93C/scan_28/*`
- **Cause**: 6 scan files referenced by Scan ID `34` were absent from `backend/uploads/` on disk.
- **Correction**: Located originals inside `scans.zip` and restored all 6 files (`front_5927312d0e.jpg`, `hairline_cc717f88ca.jpg`, `left_profile_7f030a3abb.jpg`, `right_profile_2ceebc5046.jpg`, `top_scalp_beaca3c612.jpg`, `multi_angle_analysis.json`) to `backend/uploads/scans/DRM-4021D93C/scan_28/`.

### Issue 2: Missing Scan 21 Media (`DRM-976F2ABC`, `scan_21`) — PRESERVED & HANDLED GRACEFULLY
- **Severity**: Medium (Data loss external to current workspace)
- **Affected Record**: `scans.id=21`, `user_id=1`, `created_at=2026-12-13 08:31:27.098701`
- **Cause**: Six referenced paths (`front_135f6b3d3d.jpg`, `left_profile_cbcc1426e7.jpg`, `right_profile_198e3d395e.jpg`, `hairline_dd4b6c9e32.jpg`, `top_scalp_2b481e136a.jpg`, `scan_21_heatmap_461fc849ba.jpg`) do not exist anywhere on disk or in any `.zip` archive.
- **Correction**: Preserved DB record intact without fabricating replacements; added disk existence checks (`backend/app/services/storage_service.py:upload_file_exists`, `backend/app/routers/scans.py:_resolve_media_ref`) returning `media_available=False`, `missing_media=['front', 'left', 'right', 'hairline', 'top_scalp', 'heatmap']`, and `media_unavailable_message`; updated `AnalysisView.tsx`, `DashboardView.tsx`, and `ProgressView.tsx` to render an unavailable-media notice instead of broken 404 images.

### Issue 3: 116 Unreferenced Disk Files in `backend/uploads/` — AUDITED
- **Severity**: Low
- **Cause**: Leftover mock/demo runs and historical scan/heatmap files not referenced by active `dermavision.db` rows.
- **Correction**: Generated [orphaned_uploads_audit.csv](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/orphaned_uploads_audit.csv) with SHA-256 hashes, sizes, duplicate counts, DB patient/scan hints, and zip archive cross-checks (`52` unreferenced patient scan files, `42` mock demo artifacts, `16` unreferenced scan heatmaps, `6` unreferenced upload artifacts; `0` hash matches against DB-referenced files). Preserved untouched for manual review.

---

## 3. Atomic Backup & Restore Procedures
Implemented and verified in [scripts/backup_data.py](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/scripts/backup_data.py) and [scripts/restore_data.py](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/scripts/restore_data.py):
- **Backup**: Uses `sqlite3.Connection.backup()` + `PRAGMA integrity_check` + `uploads.zip` + SHA-256 `manifest.json`.
- **Restore**: Validates SHA-256 checksums and `PRAGMA integrity_check`, creates a `.pre_restore_<timestamp>.db` safety snapshot, and restores atomically with Zip-Slip path containment checks.
- **Verification**: Executed full roundtrip backup + restore into an isolated temp directory (`integrity=ok`, `users=9`, `scans=26`, `restored_files=216`).
