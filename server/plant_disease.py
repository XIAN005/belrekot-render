"""Rekonesans maladi plant pa foto (modèl lokal ONNX, CPU, san GPU).
Fichye yo (fè pa notebook BelRekot_maladi_tomat.ipynb) : models/maladi_tomat.onnx + models/maladi_tomat.json.
Si fichye yo pa la, sèvè a mache nòmalman (Gemini sèl) — modèl la se yon plis, pa yon obligasyon."""
import base64, io, json, os, time, urllib.request
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = os.getenv("BELREKOT_DISEASE_MODEL", os.path.join(HERE, "models", "maladi_tomat.onnx"))
LABELS = os.getenv("BELREKOT_DISEASE_LABELS", os.path.join(HERE, "models", "maladi_tomat.json"))
SURE = float(os.getenv("BELREKOT_DISEASE_SURE", "0.70"))       # sou sa: "mwen prèske sèten"
MARGIN = float(os.getenv("BELREKOT_DISEASE_MARGIN", "0.20"))   # écart minimum avec la 2e hypothèse

_S = {"sess": None, "meta": None, "tried": False, "down_until": 0.0}

# Serveur GPU déporté (Colab + tunnel Cloudflare) : si GPU_SERVER_URL est défini, on lui demande d'abord le diagnostic.
# S'il est absent ou injoignable : modèle ONNX local s'il existe, sinon None → /api/chat laisse Gemini Vision seul (aucune erreur).
GPU_URL = os.getenv("GPU_SERVER_URL", "").strip().rstrip("/")
GPU_TIMEOUT = float(os.getenv("GPU_SERVER_TIMEOUT", "6"))
GPU_COOLDOWN = float(os.getenv("GPU_SERVER_COOLDOWN", "60"))   # après un échec, on n'essaie plus pendant N secondes


def load():
    """Charge le modèle une fois ; retourne True s'il est prêt."""
    if _S["tried"]:
        return _S["sess"] is not None
    _S["tried"] = True
    if not (os.path.exists(MODEL) and os.path.exists(LABELS)):
        return False
    try:
        import onnxruntime as ort
        _S["meta"] = json.load(open(LABELS, encoding="utf-8"))
        _S["sess"] = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
    except Exception as e:                       # modèle illisible : on continue sans lui
        print("modèl maladi pa chaje:", e); _S["sess"] = None
    return _S["sess"] is not None


def remote_ok():
    return bool(GPU_URL) and time.time() >= _S["down_until"]


def ready():
    return load() or remote_ok()


def crop_names():
    if load():
        return [x.lower() for x in (_S["meta"] or {}).get("crop_names", [])]
    return ["tomat", "tomate", "tomato"] if remote_ok() else []


def predict_remote(image_b64: str, top=3):
    """Demande le diagnostic au serveur GPU ; None si injoignable (et on se met en pause GPU_COOLDOWN s)."""
    if not remote_ok():
        return None
    try:
        req = urllib.request.Request(GPU_URL + "/api/diagnose", data=json.dumps({"image_b64": image_b64}).encode(), headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=GPU_TIMEOUT) as r:
            res = json.loads(r.read().decode())
        if isinstance(res, dict) and res.get("top"):
            return res
        _S["down_until"] = time.time() + GPU_COOLDOWN
    except Exception as e:
        print("sèvè GPU pa reponn, mwen pase sou modèl lokal/Gemini:", type(e).__name__)
        _S["down_until"] = time.time() + GPU_COOLDOWN
    return None


def preprocess(jpeg: bytes, size: int, mean, std):
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(jpeg))).convert("RGB").resize((size, size), Image.BILINEAR)
    a = (np.asarray(im, dtype=np.float32) / 255.0 - np.array(mean, dtype=np.float32)) / np.array(std, dtype=np.float32)
    return a.transpose(2, 0, 1)[None].astype(np.float32)


def predict(image, top=3):
    """image : octets JPEG/PNG ou base64. Retourne {top:[{id,ht,p,healthy}], sure, healthy} ou None si modèle absent."""
    if isinstance(image, str):
        r = predict_remote(image.split(",")[-1], top)
        if r:
            return r
    if not load():
        return None
    if isinstance(image, str):
        image = base64.b64decode(image.split(",")[-1])
    m = _S["meta"]; x = preprocess(image, m.get("size", 224), m.get("mean", [.485, .456, .406]), m.get("std", [.229, .224, .225]))
    sess = _S["sess"]; z = sess.run(None, {sess.get_inputs()[0].name: x})[0][0].astype(np.float64)
    e = np.exp(z - z.max()); p = e / e.sum()
    idx = np.argsort(-p)[:top]; cls = m["classes"]
    res = [{"id": cls[i]["id"], "ht": cls[i]["ht"], "p": round(float(p[i]), 3), "healthy": bool(cls[i].get("healthy"))} for i in idx]
    sure = res[0]["p"] >= SURE and (len(res) < 2 or res[0]["p"] - res[1]["p"] >= MARGIN)
    return {"crop": m.get("crop"), "top": res, "sure": bool(sure), "healthy": bool(sure and res[0]["healthy"])}


def hint(res):
    """Phrase (en kreyòl) ajoute nan kesyon Gemini : yon endis, pa yon verite."""
    if not res:
        return ""
    t = res["top"]; a = t[0]
    if res["sure"]:
        what = "plant la sanble an sante" if a["healthy"] else f"sa sanble {a['ht']}"
        return f"[Endis modèl vizyon lokal la ({res['crop']}): {what} ({round(a['p'] * 100)}%). Gade foto a tèt ou epi konfime oswa korije. Pa di se yon sètitid.]"
    ch = ", ".join(f"{x['ht']} {round(x['p'] * 100)}%" for x in t[:2])
    return f"[Endis modèl vizyon lokal la ({res['crop']}) pa sèten: {ch}. Di sa klèman epi mande yon foto pi pre (fèy la, anba fèy la).]"
