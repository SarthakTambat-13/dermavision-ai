# Dr.Derma AI — Unused & Archived Files Report

## 1. Summary
All backend Python modules (`backend/app/**/*.py`) and 18 of 19 files under `frontend/src/` were verified via import/reference analysis to be actively used. Legacy Streamlit V1 modules and obsolete root utilities were safely moved to `legacy_v1_archive/` (zero data or source deleted), and legacy V1 Python packages were removed from `.venv` after confirming zero references from `backend/`.

---

## 2. Safely Archived Legacy Streamlit V1 Files (`legacy_v1_archive/`)

| Item | Original Location | Reason Archived | References in Active V2 |
| :--- | :--- | :--- | :--- |
| `app.py` | Project root | Legacy Streamlit V1 entrypoint; prevented accidental V1 launch | None |
| `ai_engine.py` | Project root | Legacy V1 CV module (superseded by `backend/app/services/ai_service.py`) | None |
| `database.py` | Project root | Legacy V1 raw SQLite module (superseded by `backend/app/database.py` + `models/`) | None |
| `chatbot_engine.py`, `groq_chatbot.py` | Project root | Legacy V1 chatbot modules (superseded by `backend/app/services/chatbot_service.py`) | None |
| `pdf_report.py` | Project root | Legacy V1 report builder (superseded by `backend/app/services/report_service.py`) | None |
| `recommendations.py`, `routine_generator.py` | Project root | Legacy V1 recommendation/routine scripts (superseded by `recommendation_service.py`) | None |
| `styles.py`, `translations.py`, `ui_components.py` | Project root | Legacy Streamlit UI/CSS/translation helpers | None |
| `locales/` | Project root | Legacy V1 translation JSON files (`translations.py`) | None |
| `model_evaluation.py`, `evaluation_report.json` | Project root | Legacy V1 offline evaluation script & snapshot | None |
| `test_chatbot.py`, `check_indent.py`, `scratch_cleanup.py` | Project root | Legacy V1 debug/test scripts | None |
| `requirements.txt` | Project root | Legacy V1 Streamlit dependencies (prevented Docker/PaaS picking wrong requirements) | None |

---

## 3. Unreferenced / Optional Items Retained (Manual Confirmation Recommended)

| Item | Location | Status | Notes |
| :--- | :--- | :--- | :--- |
| `frontend/src/i18n.ts` | `frontend/src/i18n.ts` | Retained (unreferenced) | Static English dictionary; 0 imports in `frontend/src/`. Safe to remove if multilingual UI isn't planned. |
| `frontend/yarn.lock` | `frontend/yarn.lock` | Retained (secondary lockfile) | Project uses `npm` + `package-lock.json` (`frontend/Dockerfile` uses `npm ci`); safe to remove if Yarn is unused. |
| `orphaned_uploads_audit.csv` | Project root | Generated audit artifact | Lists 116 unreferenced files in `backend/uploads/` (`mock_*`, unreferenced scan folders/heatmaps). Excluded from git & Docker. |
| 116 unreferenced media files | `backend/uploads/` | Retained untouched | Preserved per strict non-deletion rule; review [orphaned_uploads_audit.csv](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/orphaned_uploads_audit.csv) before archiving/deleting. |
| `scans.zip`, `heatmaps.zip` | Project root | Retained archive bundles | Excluded from git (`.gitignore`) and Docker (`.dockerignore`). |
| `backup_original/` | Project root | Not present / already removed prior | Listed in `README.md`; not present on disk. |

---

## 4. Removed Legacy Python Dependencies from `.venv`
Verified zero references in `backend/` before uninstalling from `.venv`:
- `streamlit` (`1.68.0`)
- `altair` (`6.4.0`)
- `pydeck` (`0.9.4`)
- `watchdog` (`7.1.1`)
- `passlib` (`1.9.6`) — `backend/app/services/auth_service.py` uses `bcrypt` directly.

Result: `.venv` `pip check` passed (`No broken requirements found.`), and [backend/requirements.lock.txt](file:///c:/Users/Asus/Desktop/Dr.Derma/dermavision-ai/backend/requirements.lock.txt) was regenerated with 79 pinned packages.
