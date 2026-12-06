"""Voix déportée : le serveur léger (Render, CPU) confie /api/tts et /api/stt à un serveur GPU (Colab + tunnel).

Variable d'environnement : VOICE_SERVER_URL = adresse du tunnel (sans « / » final). Absente = rien ne change.
Si le serveur GPU est injoignable : mise en pause VOICE_COOLDOWN secondes, et l'app se rabat sur la voix/dictée du téléphone.
Sans dépendance (urllib seulement) : testable sans FastAPI.
"""
import json
import os
import threading
import time
import urllib.request
import uuid

URL = os.getenv("VOICE_SERVER_URL", "").strip().rstrip("/")
TIMEOUT_TTS = float(os.getenv("VOICE_TTS_TIMEOUT", "40"))
TIMEOUT_STT = float(os.getenv("VOICE_STT_TIMEOUT", "30"))
COOLDOWN = float(os.getenv("VOICE_COOLDOWN", "30"))
_S = {"down_until": 0.0, "probe_at": 0.0, "voice": False, "speech": False, "busy": False}


def configured() -> bool:
    return bool(URL)


def available() -> bool:
    return bool(URL) and time.time() >= _S["down_until"]


def mark_down():
    _S["down_until"] = time.time() + COOLDOWN
    _S["voice"] = _S["speech"] = False


def forward(path: str, data: bytes, headers: dict, timeout: float):
    """Envoie la requête au serveur GPU ; renvoie (octets, content-type). Lève une exception (et met en pause) si ça échoue."""
    try:
        req = urllib.request.Request(URL + path, data=data, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read(), r.headers.get("Content-Type", "application/octet-stream")
    except Exception:
        mark_down()
        raise


def multipart(fields: dict, file_field: str, filename: str, ctype: str, content: bytes):
    """Fabrique un corps multipart/form-data (audio + langue) -> (corps, en-tête Content-Type)."""
    b = "bk" + uuid.uuid4().hex
    out = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
    out += f'--{b}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\nContent-Type: {ctype}\r\n\r\n'.encode() + content + f"\r\n--{b}--\r\n".encode()
    return out, f"multipart/form-data; boundary={b}"


def _probe():
    try:
        with urllib.request.urlopen(URL + "/api/health", timeout=4) as r:
            h = json.loads(r.read().decode())
        _S["voice"], _S["speech"] = bool(h.get("voice_ready")), bool(h.get("speech_ready"))
        if not (_S["voice"] or _S["speech"]):
            _S["down_until"] = time.time() + COOLDOWN
    except Exception:
        mark_down()
    finally:
        _S["probe_at"] = time.time(); _S["busy"] = False


def status():
    """(voice_ready, speech_ready) du serveur GPU, d'après la dernière sonde (rafraîchie en arrière-plan toutes les 20 s : /api/health ne bloque jamais)."""
    if not URL:
        return False, False
    if not _S["busy"] and time.time() - _S["probe_at"] > 20 and time.time() >= _S["down_until"]:
        _S["busy"] = True
        threading.Thread(target=_probe, daemon=True).start()
    return _S["voice"], _S["speech"]
