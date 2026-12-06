"""Voix déportée (Render -> Colab) : transfert, repli silencieux, pause, sonde non bloquante."""
import http.server, json, sys, threading, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
import voice_proxy as vp


def _fresh(url):
    vp.URL = url; vp._S.update({"down_until": 0.0, "probe_at": 0.0, "voice": False, "speech": False, "busy": False})


class H(http.server.BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        b = json.dumps({"voice_ready": True, "speech_ready": True}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0)); body = self.rfile.read(n)
        self.send_response(200); self.send_header("Content-Type", "audio/mpeg" if self.path == "/api/tts" else "application/json"); self.end_headers()
        self.wfile.write(b"ID3" + body[:20] if self.path == "/api/tts" else json.dumps({"text": "bonjou", "len": n}).encode())


def _serve():
    srv = http.server.HTTPServer(("127.0.0.1", 0), H); threading.Thread(target=srv.serve_forever, daemon=True).start(); return srv


def test_not_configured_does_nothing():
    _fresh("")
    assert not vp.configured() and not vp.available() and vp.status() == (False, False)


def test_forward_tts_and_stt_to_gpu_server():
    srv = _serve(); _fresh(f"http://127.0.0.1:{srv.server_port}")
    out, ct = vp.forward("/api/tts", json.dumps({"text": "Bonjou"}).encode(), {"Content-Type": "application/json"}, 5)
    assert ct == "audio/mpeg" and out.startswith(b"ID3")
    body, hdr = vp.multipart({"lang": "ht"}, "audio", "a.webm", "audio/webm", b"\x00" * 50)
    assert b'name="lang"' in body and b'filename="a.webm"' in body and hdr.startswith("multipart/form-data; boundary=")
    out, _ = vp.forward("/api/stt", body, {"Content-Type": hdr}, 5)
    assert json.loads(out)["text"] == "bonjou"
    srv.shutdown()


def test_unreachable_gpu_pauses_then_recovers():
    _fresh("http://127.0.0.1:9")
    try:
        vp.forward("/api/tts", b"{}", {"Content-Type": "application/json"}, 1); assert False
    except Exception:
        pass
    assert not vp.available()                      # en pause : plus d'essai pendant COOLDOWN
    vp._S["down_until"] = 0.0; assert vp.available()


def test_status_probe_is_non_blocking_and_reports_gpu():
    srv = _serve(); _fresh(f"http://127.0.0.1:{srv.server_port}")
    t0 = time.time(); first = vp.status(); assert time.time() - t0 < .5 and first == (False, False)   # ne bloque pas /api/health
    for _ in range(40):
        time.sleep(.05)
        if vp.status() == (True, True): break
    assert vp.status() == (True, True)
    srv.shutdown()
