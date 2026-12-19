import os
import sys
import numpy as np

# Ensure backend directory is first in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.main import app
from app.ml import skin_predictor, hair_predictor, ModelLoader, SKIN_CLASSES, HAIR_CLASSES
from app.database import get_db
from app.models.user import User
from fastapi.testclient import TestClient

client = TestClient(app)

# 1. Backend Health Check
res = client.get("/api/health")
assert res.status_code == 200
print("[PASS] 1. Backend startup & health: 200 OK")

# 2. Database Read-only Check
db = next(get_db())
users = db.query(User).all()
assert len(users) >= 6, f"Expected at least 6 users, found {len(users)}"
db.close()
print(f"[PASS] 2. Database connection: {len(users)} users verified")

# 3. Model Loader & ML Interface status
status = ModelLoader.get_model_status()
assert status["skin_model"] == "heuristic_cv_baseline"
print("[PASS] 3. ML Interface active:", status["skin_model"])

# 4. MediaPipe FaceMesh / FaceLandmarker check
from app.services.ai_service import HAS_MEDIAPIPE, _MP_BACKEND, _extract_face_landmarks
import cv2
assert HAS_MEDIAPIPE, "MediaPipe FaceMesh/FaceLandmarker should be active"
sample_img = cv2.imread(os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads", "scans", "DRM-4021D93C", "scan_21", "front_d8ce7d4f1f.jpg"))
assert sample_img is not None, "Sample scan image missing"
lms = _extract_face_landmarks(sample_img)
assert lms is not None and len(lms) >= 468, "Expected >=468 MediaPipe facial landmarks"
print(f"[PASS] 4. MediaPipe ({_MP_BACKEND}) detected {len(lms)} facial landmarks on real scan")

# 5. Predictors in-memory check
dummy = np.zeros((480, 640, 3), dtype=np.uint8)
dummy[:] = (200, 210, 220)
s_res, _, _ = skin_predictor.predict({"front": dummy})
h_res = hair_predictor.predict({"top_scalp": dummy})
assert all(k in s_res for k in ["Acne", "Pimples", "Blackheads", "Whiteheads", "Pigmentation", "Dark Spots", "Tanning", "Redness", "Open Pores"])
assert all(k in h_res for k in ["Dandruff", "Dry Hair", "Oily Scalp", "Receding Hairline"])
print("[PASS] 5. ML Predictors callable: 9 active skin biomarkers & 4 active hair conditions validated")

print("ALL READ-ONLY BACKEND VERIFICATION CHECKS PASSED!")
