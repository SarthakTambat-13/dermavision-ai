# Dr.Derma AI — AI & Computer Vision Validation Report

## 1. Pipeline Architecture & Honest Provenance
- **Face Landmark Detection**: Pretrained MediaPipe `FaceLandmarker` (`backend/app/ml/models/face_landmarker.task`, `3,758,596` bytes) via `mediapipe==0.10.35` Tasks API (`_MP_BACKEND = "tasks"`), with geometric OpenCV fallback if a face is not detected.
- **Skin & Hair Analysis**: Heuristic OpenCV processing (`analyze_skin_cv`, `analyze_hair_cv` in `backend/app/services/ai_service.py`) returning `is_trained_ml = False` and `skin_model_backend = "heuristic_cv_baseline"`.
- **Trained Weights Status**: `backend/app/ml/models/` contains `face_landmarker.task` and `README.md` only (`artifacts_present: []`). No trained `.onnx` or `.pt` skin/hair weights exist; none were fabricated.

---

## 2. Edge-Case, Lighting & Latency Validation (`ai_edge_cases.py`)

| Test Case | Observed Behavior | Status |
| :--- | :--- | :--- |
| Empty payload (`0` bytes) | Rejected by `validate_image_upload` (`Empty image upload is not allowed.`) | **PASS** |
| Fake image (`<html>...`) | Rejected (`Corrupted or unreadable image file.`) | **PASS** |
| Corrupted JPEG header | Rejected (`Corrupted or unreadable image file.`) | **PASS** |
| Undersized (`32x32`) image | Rejected (`Image dimensions too small (32x32). Minimum is 64x64.`) | **PASS** |
| Disallowed MIME (`image/gif`) | Rejected (`Unsupported image MIME type 'image/gif'.`) | **PASS** |
| Oversized (`>10 MB`) upload | Stream-aborted in 64 KB chunks with HTTP `413` (`test_suite.py`) | **PASS** |
| Severely blurred face | Flagged `is_clear=False`, `clarity_score=20.0`, `angles.front.status='unclear'` | **PASS** |
| No-face synthetic image | `landmarks=None`, `bounding_boxes=0`, all `9` skin metrics `0.0` (no background false positives) | **PASS** |
| Dual-face stitched image (`720x2560`) | Output heatmap matched exact input shape `(720, 2560, 3)`; note: `num_faces=1` + wide aspect reduced MediaPipe landmark detection (`0` landmarks -> geometric fallback handled safely) | **PASS** |
| Dark / Underexposed lighting | `scope=facial_skin_mask`, `exposure_status='underexposed'`, `mean_brightness=30.18` | **PASS** |
| Overexposed lighting | `scope=facial_skin_mask`, `exposure_status='overexposed'`, `mean_brightness=236.7` | **PASS** |
| Uneven left/right lighting | `is_uneven_lighting=True`, `cheek_luminance_diff=107.0` | **PASS** |
| Singleton `FaceLandmarker` reuse | `_get_face_landmarker() is _get_face_landmarker()` = `True` (no per-request reload) | **PASS** |
| Real `1280x720` face landmarks & CV latency | `478` landmarks in `127.5 ms`; full `analyze_skin_cv` `[751.9 - 993.3] ms`; `analyze_hair_cv` `252.8 ms` | **PASS** |

---

## 3. Clinical Safety & Future Model Integration Requirements
- **Medical Disclaimer**: Non-diagnostic disclaimers remain enforced across `ScanDetailResponse`, `AnalysisView.tsx`, `chatbot_service.py`, and `report_service.py`. Clinical diagnostic accuracy is **not claimed** without independent validation against clinician-labeled datasets across Fitzpatrick I–VI skin types.
- **Expected Trained Model Drop-in Format**:
  - Files: `backend/app/ml/models/skin_model.onnx` (or `.pt`) and `hair_model.onnx` (or `.pt`).
  - Input: `[Batch, 3, 224, 224]` RGB `float32` ImageNet-normalized tensor (verified via `preprocess_image_for_model`).
  - Outputs: `11` logits/probabilities matching `SKIN_CLASSES` and `7` matching `HAIR_CLASSES`.
