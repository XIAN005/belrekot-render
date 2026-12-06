"""Tès sèvè a anvan w konekte telefòn nan. Lanse sèvè a dabò, epi:   python voice_test.py [http://localhost:8000]

Li fè 4 bagay epi bay tan chak etap la (se sa ki dekri si demo a ap santi l rapid oswa dousman):
  1. /api/health          : ki modèl ki chaje
  2. /api/chat            : kesyon kiltivatè yo, ki zouti Makandal rele, ki repons li bay
  3. /api/tts + /api/stt  : Fatiman li yon fraz, Oswald tande l ankò (bouk konplè, fraz la dwe tounen prèske menm)
Sove odyo a nan voice_test_out.mp3 (oswa .wav) pou w tande l ak zòrèy ou.
"""
import json
import sys
import time
import urllib.error
import urllib.request
import uuid

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000").rstrip("/")
QUESTIONS = [  # (kesyon, ki sa nou espere wè)
    ("Ki tan l ap fè Okap kounye a?", "zouti weather"),
    ("Ki lè pou m plante mayi?", "lookup_knowledge -> fich Mayi"),
    ("Konbyen dlo manyòk bezwen?", "lookup_knowledge -> fich Manyòk"),
    ("Fèy tomat mwen yo gen tach nwa, kisa sa ye?", "lookup_knowledge -> Tomat maladi"),
    ("Si m achte 4 sak angrè a 1250 goud chak, konbyen sa fè?", "zouti calculate = 5000"),
    ("Kiyès ki prezidan Etazini?", "pa dwe envante: search_web oswa 'm pa konnen'"),
]


def call(path, data=None, headers=None, raw=False):
    """Appelle l'API et mesure la durée."""
    req = urllib.request.Request(BASE + path, data=data, headers=headers or {})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            body = r.read()
    except urllib.error.HTTPError as e:   # montre rezon an (ex: Gemini 404/429), pa sèlman "502"
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:400]}")
    return (body if raw else json.loads(body)), time.time() - t0


def post_json(path, obj):
    """POST JSON simple."""
    return call(path, json.dumps(obj).encode(), {"Content-Type": "application/json"}, raw=path == "/api/tts")


def multipart(path, name, filename, blob, fields):
    """Construit un envoi multipart (audio) sans dépendance."""
    b = uuid.uuid4().hex
    parts = b"".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in fields.items())
    parts += f'--{b}\r\nContent-Disposition: form-data; name="{name}"; filename="{filename}"\r\nContent-Type: audio/wav\r\n\r\n'.encode() + blob + f"\r\n--{b}--\r\n".encode()
    return call(path, parts, {"Content-Type": f"multipart/form-data; boundary={b}"})


def audio_seconds(data, ext):
    """Dire odyo a an segonn (WAV: tèt fichye a; MP3: ffprobe)."""
    if ext == "wav":
        return (len(data) - 44) / 2 / 24000
    import subprocess
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", "-i", "pipe:0"], input=data, capture_output=True, timeout=20)
        return float(r.stdout.decode().strip())
    except Exception:
        return len(data) * 8 / 40000  # apwoksimasyon: 40 kb/s


def main():
    """Test de bout en bout : TTS, STT, puis 6 questions au chat (outils inclus)."""
    h, _ = call("/api/health")
    print("1. sante:", h)
    print("\n2. chat")
    for q, want in QUESTIONS:
        try:
            r, dt = post_json("/api/chat", {"q": q, "city": "Okap", "crop": "Mayi"})
            tools = ", ".join(t["tool"] for t in r.get("tools", [])) or "(pa gen zouti)"
            print(f"  [{dt:4.1f}s] {q}\n          espere: {want}\n          zouti: {tools}\n          repons: {r['text']}")
        except Exception as e:
            print(f"  ERÈ {q}: {e}")
    print("\n3. bouk vwa (Fatiman -> Oswald)")
    phrase = "Nan Okap li fè 26 degre, prèske klè. Pou mayi a, simaye nan kòmansman lapli."
    try:
        wav, t_tts = post_json("/api/tts", {"text": phrase})
        ext = "wav" if wav[:4] == b"RIFF" else "mp3"  # sèvè a voye MP3 pa defo (10x pi lejè sou rezo fèb)
        open("voice_test_out." + ext, "wb").write(wav)
        sec = audio_seconds(wav, ext)
        print(f"  TTS: {t_tts:.1f}s pou {sec:.1f}s odyo, {len(wav) / 1024:.0f} Ko ({ext}); faktè tan reyèl {t_tts / max(sec, .1):.1f}x, anba 1 = pi vit ke l ap pale")
        out, t_stt = multipart("/api/stt", "audio", "a.wav", wav, {"lang": "ht"})
        print(f"  STT: {t_stt:.1f}s\n  orijinal : {phrase}\n  tande    : {out.get('text')}")
    except Exception as e:
        print("  ERÈ bouk vwa:", e)
    print("\nTan total yon vire (tande + reponn + pale) se pi gwo risk demo a: si l depase ~8 s, itilize GPU oswa mete vwa navigatè a.")


if __name__ == "__main__":
    main()
