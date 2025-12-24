import base64
import io
import numpy as np
import cv2
from fastapi.testclient import TestClient
from backend import main

# Replace heavy YOLO model with a lightweight fake for tests
class FakeResult:
    def __init__(self, image):
        self.boxes = None
        self._img = image
    def plot(self):
        return self._img

class FakeModel:
    def __call__(self, image, **kwargs):
        return [FakeResult(image)]
    @property
    def names(self):
        return {0: "person", 1: "bag"}

main.threat_engine.model = FakeModel()

client = TestClient(main.app)

def make_jpg_bytes():
    img = np.zeros((100,100,3), dtype=np.uint8)
    _, buf = cv2.imencode('.jpg', img)
    return buf.tobytes()


def test_infer_endpoint_returns_ok():
    img_bytes = make_jpg_bytes()
    files = {'file': ('test.jpg', img_bytes, 'image/jpeg')}
    r = client.post('/infer', files=files)
    assert r.status_code == 200
    data = r.json()
    assert 'detections' in data
    assert 'annotated' in data


def test_model_switch_not_found():
    r = client.post('/model/switch', params={'model_path': 'models/nonexistent.pt'})
    assert r.status_code == 404
