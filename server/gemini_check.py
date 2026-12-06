"""Tès rapid modèl Gemini yo (ki youn mache, ki vitès, èske zouti yo pase).   python gemini_check.py
Chak modèl jwenn 3 tès: (A) tèks senp, (B) ak zouti (function calling), (C) tèks ak reflechi 'low'.
Voye rezilta a bay Claude. Pa janm kole kle a nan yon mesaj."""
import concurrent.futures as cf
import json
import os
import re
import time
import urllib.error
import urllib.request

KEY = os.environ["GEMINI_API_KEY"]
BASE = os.getenv("GEMINI_BASE", "https://generativelanguage.googleapis.com/v1beta")
HDR = {"Content-Type": "application/json", "x-goog-api-key": KEY}


def names():
    """Noms de modèles Gemini disponibles pour la clé."""
    req = urllib.request.Request(f"{BASE}/models?pageSize=100", headers=HDR)
    with urllib.request.urlopen(req, timeout=20) as r:
        return [m["name"].split("/")[-1] for m in json.load(r).get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]


def pick(ns):
    """Choisit les modèles flash/lite à tester."""
    bad = ("image", "tts", "live", "audio", "robotics", "computer", "omni", "transcribe", "preview", "exp", "thinking", "8b", "antigravity", "research", "nano", "lyria")
    fl = [n for n in ns if n.startswith("gemini-") and "flash" in n and not any(b in n for b in bad)]
    ver = lambda n: [int(x) for x in re.findall(r"\d+", n)]
    full = sorted([n for n in fl if "lite" not in n and "latest" not in n], key=ver, reverse=True)[:4]
    lite = sorted([n for n in fl if "lite" in n and "latest" not in n], key=ver, reverse=True)[:3]
    alias = [n for n in ns if n in ("gemini-flash-latest", "gemini-flash-lite-latest")]
    return full + lite + alias


def call(model, body, timeout=60):
    """Un appel generateContent ; renvoie (durée, texte ou erreur)."""
    t = time.time()
    req = urllib.request.Request(f"{BASE}/models/{model}:generateContent", data=json.dumps(body).encode(), headers=HDR)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            d = json.load(r)
        parts = (d.get("candidates") or [{}])[0].get("content", {}).get("parts", [])
        fc = [p["functionCall"]["name"] for p in parts if "functionCall" in p]
        txt = " ".join(p.get("text", "") for p in parts if not p.get("thought")).strip().replace("\n", " ")
        th = d.get("usageMetadata", {}).get("thoughtsTokenCount")
        return "OK", time.time() - t, ("appel " + ",".join(fc)) if fc else txt[:70], th
    except urllib.error.HTTPError as e:
        return f"HTTP {e.code}", time.time() - t, e.read().decode(errors="replace")[:110].replace("\n", " "), None
    except Exception as e:
        return "ERR", time.time() - t, str(e)[:70], None


Q = {"role": "user", "parts": [{"text": "Di bonjou ak yon kiltivatè ayisyen an kreyòl ayisyen, nan yon fraz."}]}
Q2 = {"role": "user", "parts": [{"text": "Ki tan l ap fè Okap kounye a?"}]}
TOOL = [{"function_declarations": [{"name": "weather", "description": "Tan an dirèk pou yon vil ayisyen.", "parameters": {"type": "object", "properties": {"place": {"type": "string"}}, "required": ["place"]}}]}]
TESTS = {
    "A texte": lambda: {"contents": [Q], "generationConfig": {"maxOutputTokens": 200}},
    "B outils": lambda: {"contents": [Q2], "tools": TOOL, "generationConfig": {"maxOutputTokens": 300}},
    "C low": lambda: {"contents": [Q], "generationConfig": {"maxOutputTokens": 200, "thinkingConfig": {"thinkingLevel": "low"}}},
}


def run(model):
    """Teste chaque modèle : A texte simple, B appel d'outil, C thinkingLevel bas."""
    return model, {k: call(model, f()) for k, f in TESTS.items()}


if __name__ == "__main__":
    ms = pick(names())
    print("Modèl teste:", ms, "\n")
    with cf.ThreadPoolExecutor(3) as ex:
        for model, res in ex.map(run, ms):
            print(f"== {model}")
            for k, (st, sec, txt, th) in res.items():
                print(f"   {k:8s} {st:9s} {sec:5.1f}s  reflechi={th}  {txt}")
    print("\nChwazi modèl ki gen A, B ak C an OK epi ki pi vit; mete l nan GEMINI_MODEL.")
