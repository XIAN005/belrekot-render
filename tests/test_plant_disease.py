import io, json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "server"))
import plant_disease as pd
from PIL import Image

META = {"crop": "Tomat", "crop_names": ["tomat", "tomate", "tomato"], "size": 224, "classes": [
    {"id": "healthy", "ht": "plant an sante", "healthy": True}, {"id": "blight", "ht": "brilur bonè"}, {"id": "mold", "ht": "moufa fèy"}]}


class FakeSess:
    def __init__(self, logits): self.logits = logits
    def get_inputs(self): return [type("I", (), {"name": "x"})()]
    def run(self, _, feed):
        assert feed["x"].shape == (1, 3, 224, 224) and feed["x"].dtype == np.float32
        return [np.array([self.logits], dtype=np.float32)]


def jpeg():
    b = io.BytesIO(); Image.new("RGB", (300, 200), (30, 160, 40)).save(b, "JPEG"); return b.getvalue()


def setup(logits):
    pd._S.update(sess=FakeSess(logits), meta=META, tried=True)


def test_sure_disease():
    setup([0.0, 6.0, 0.0]); r = pd.predict(jpeg())
    assert r["sure"] and not r["healthy"] and r["top"][0]["id"] == "blight"
    assert "brilur bonè" in pd.hint(r) and "sètitid" in pd.hint(r)


def test_healthy():
    setup([6.0, 0.0, 0.0]); r = pd.predict(jpeg()); assert r["healthy"] and "an sante" in pd.hint(r)


def test_unsure_asks_closer_photo():
    setup([1.0, 1.2, 0.9]); r = pd.predict(jpeg()); assert not r["sure"] and "pa sèten" in pd.hint(r)


def test_base64_and_absent_model():
    import base64
    setup([0.0, 6.0, 0.0]); assert pd.predict(base64.b64encode(jpeg()).decode())["top"][0]["id"] == "blight"
    pd._S.update(sess=None, meta=None, tried=True); assert pd.predict(jpeg()) is None and pd.hint(None) == ""


# ── Serveur GPU déporté (GPU_SERVER_URL) : repli propre, sans erreur ──
def test_gpu_remote_unreachable_falls_back(monkeypatch):
    import time
    monkeypatch.setattr(pd, "GPU_URL", "http://127.0.0.1:9")      # port fermé
    monkeypatch.setattr(pd, "GPU_TIMEOUT", 1.0)
    pd._S["down_until"] = 0.0
    assert pd.predict_remote("AAAA") is None                      # échec silencieux
    assert pd._S["down_until"] > time.time()                      # mise en pause
    assert pd.remote_ok() is False                                # plus d'essai pendant le cooldown
    pd._S["down_until"] = 0.0


def test_gpu_remote_used_when_available(monkeypatch):
    import io, json as _j
    class R(io.BytesIO):
        def __enter__(s): return s
        def __exit__(s, *a): pass
    out = {"crop": "Tomat", "top": [{"id": "x", "ht": "x", "p": .9, "healthy": False}], "sure": True, "healthy": False}
    monkeypatch.setattr(pd, "GPU_URL", "http://gpu.example")
    pd._S["down_until"] = 0.0
    monkeypatch.setattr(pd.urllib.request, "urlopen", lambda req, timeout=0: R(_j.dumps(out).encode()))
    assert pd.predict("data:image/jpeg;base64,AAAA") == out
    assert "tomat" in pd.crop_names()
