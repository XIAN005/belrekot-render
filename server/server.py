"""Sèvè BèlRekòt: Oswald (tande) -> cèvo (Gemini oswa Makandal, ak zouti) -> Fatiman (pale), tout an kreyòl.

Teste sou Colab (T4): chajman Oswald/Fatiman, /api/stt, /api/tts, Gemini ak chèn bakòp modèl. Poko teste sou yon vrè
telefòn, ni ak Makandal lokal nan kondisyon final yo. Kòmanse ak `python voice_test.py` anvan w konekte telefòn nan.

Modèl yo (jsbeaudry, The Trio Serie): Oswald-ASR-0.6-V2 (Apache-2.0), makandal-multiple-v2 (kondisyon Gemma),
Fatiman-TTS-v1-onnx (CC-BY-4.0: kredi jsbeaudry). Vwa yo se pou moun ki te siyen konsantman yo.

Lanse:
    sudo apt install ffmpeg
    pip install -r requirements.txt
    export GEMINI_API_KEY=...          # kle a rete sou sèvè a sèlman
    uvicorn server:app --host 0.0.0.0 --port 8000
Varyab opsyonèl: BELREKOT_LLM (gemini | makandal; defo gemini si gen kle a), GEMINI_MODEL (defo gemini-3.5-flash-lite),
GEMINI_FALLBACK, GEMINI_TIMEOUT, BELREKOT_VOICE (defo female3), BELREKOT_ASR (v1|v2), BELREKOT_NO_TTS=1,
BELREKOT_TTS_FMT (mp3|wav), BELREKOT_RATE (demann/minit pa IP), OPEN_METEO_URL, OPEN_METEO_KEY, ANTHROPIC_API_KEY (foto, si pa gen Gemini).
"""
import io
import json
import os
import re
import subprocess
import threading
import hashlib
import hmac
import plant_disease
import voice_proxy
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
try:
    import torch
except ImportError:   # image « légère » (plan B) : Gemini + fiches, sans voix locale
    torch = None
from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from knowledge import KNOWLEDGE
from tools_kreyol import FILLER, run_tool, split_calls, system_prompt
from glossary import glossary_prompt_rules
from variation import variation_prompt_rules

HERE = Path(__file__).resolve().parent
APP_DIR = HERE.parent / "app"
DEVICE = os.getenv("DEVICE", "cuda" if (torch and torch.cuda.is_available()) else "cpu")
if DEVICE == "cuda" and not (torch and torch.cuda.is_available()):   # pa gen GPU nan sesyon an: pase sou CPU olye Oswald pa chaje
    print("ATANSYON: pa gen GPU (torch pa wè CUDA), mwen pase sou CPU. Nan Colab: Exécution > Modifier le type d'exécution > GPU.")
    DEVICE = "cpu"
DTYPE = (torch.bfloat16 if DEVICE == "cuda" else torch.float32) if torch else None
TUNED = "jsbeaudry/makandal-multiple-v2"
TOOLS = json.load(open(HERE / "tools.json", encoding="utf-8"))
VOICE = os.getenv("BELREKOT_VOICE", "female3")
LOCK = threading.Lock()          # yon sèl modèl nan yon fwa: pa gen paralelis sou yon CPU/GPU piti
MISSING = "Mwen pa ka reponn kounye a (modèl la pa chaje)."
LLM = os.getenv("BELREKOT_LLM") or ("gemini" if os.getenv("GEMINI_API_KEY") else "makandal")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
GEMINI_BASE = os.getenv("GEMINI_BASE", "https://generativelanguage.googleapis.com/v1beta")
ASR_MAX_S = 30                   # yon kesyon kiltivatè a kout; limite pou pa bloke sèvè a

M = {}                           # modèl yo chaje yon fwa
ERR = {}                         # ki erè chajman an si yon modèl pa chaje (parèt nan /api/health)


def load_all():
    """Charge les modèles (Oswald, Fatiman) au démarrage ; un échec n'empêche pas le serveur de répondre."""
    t0 = time.time()
    if LLM == "makandal":
        from transformers import AutoModelForCausalLM, AutoTokenizer
        try:
            M["tok"] = AutoTokenizer.from_pretrained(TUNED)
            M["llm"] = AutoModelForCausalLM.from_pretrained(TUNED, dtype=DTYPE).to(DEVICE).eval()
        except Exception as e:
            ERR["llm"] = repr(e)[:600]; print("Makandal pa chaje:", e)
    elif LLM == "gemini" and not os.getenv("GEMINI_API_KEY"):
        ERR["llm"] = "GEMINI_API_KEY manke"
    if torch is None:
        ERR["asr"] = ERR["tts"] = "torch absent (image légère : pas de voix locale)"; print("Mòd lejè: san torch, pa gen Oswald/Fatiman (Gemini + fich sèlman).")
        return
    try:
        from oswald import V1, V2, Oswald
        M["asr"] = Oswald(V1 if os.getenv("BELREKOT_ASR") == "v1" else V2, DEVICE, DTYPE)
    except Exception as e:
        ERR["asr"] = repr(e)[:600]; print("Oswald pa chaje:", e)
    if not os.getenv("BELREKOT_NO_TTS"):
        try:
            from fatiman import Fatiman
            M["tts"] = Fatiman()
        except Exception as e:
            ERR["tts"] = repr(e)[:600]; print("Fatiman pa chaje:", e)
    print(f"chajman fini nan {time.time() - t0:.0f} s sou {DEVICE}; pare: {sorted(M)}")


app = FastAPI()
@app.exception_handler(Exception)
async def _any_error(request, exc):
    # Detay yo rete nan jounal sèvè a; pa voye chemen fichye, kle oswa detay entèn bay kliyan an.
    import traceback
    traceback.print_exc()
    return JSONResponse({"text": "Sèvè a gen yon pwoblèm entèn. Eseye ankò.",
                         "error": "internal_server_error"}, status_code=500)


# CORS: mete domèn frontend yo nan BELREKOT_CORS_ORIGINS (separe ak vigil).
# Lè aplikasyon an sèvi menm orijin ak API a, pa bezwen CORS ditou.
_CORS_ORIGINS = [x.strip() for x in os.getenv("BELREKOT_CORS_ORIGINS", "").split(",") if x.strip()]
if _CORS_ORIGINS:
    app.add_middleware(CORSMiddleware, allow_origins=_CORS_ORIGINS,
                       allow_methods=["GET", "POST"], allow_headers=["Content-Type", "Authorization"])
app.add_middleware(GZipMiddleware, minimum_size=600)  # rezo fèb: HTML/JSON ale konprese


MAX_AUDIO = 8_000_000
MAX_BODY = 6_000_000          # foto ki redui + tèks
RATE = int(os.getenv("BELREKOT_RATE", "40"))   # demann/minit pou chak IP (0 = san limit)
_HITS = {}


@app.middleware("http")
async def guard(request, call_next):
    """Garde-fou : refuse les corps trop gros (413) et limite les requêtes par minute et par IP (429)."""
    if request.url.path.startswith("/api/") and request.url.path != "/api/health":
        try:
            if int(request.headers.get("content-length") or 0) > MAX_BODY + MAX_AUDIO:
                return JSONResponse({"error": "twò gwo"}, status_code=413)
        except ValueError:
            return JSONResponse({"error": "demann move"}, status_code=400)
        if RATE:
            # Pa fè konfyans X-Forwarded-For san yon proxy otorize devan sèvè a.
            ip = request.client.host if request.client else "unknown"
            if os.getenv("BELREKOT_TRUST_PROXY") == "1":   # tunnel Cloudflare/Colab : tout vient de 127.0.0.1, on lit l'IP réelle donnée par le proxy
                ip = (request.headers.get("cf-connecting-ip") or request.headers.get("x-forwarded-for") or ip).split(",")[0].strip() or ip
            now = time.time(); q = [t for t in _HITS.get(ip, []) if now - t < 60]
            if len(q) >= RATE:
                _HITS[ip] = q
                return JSONResponse({"text": "Twòp demann. Tann yon ti moman epi eseye ankò.", "error": "rate"}, status_code=429, headers={"Retry-After": "20"})
            q.append(now); _HITS[ip] = q
            if len(_HITS) > 2000:
                _HITS.clear()
    return await call_next(request)


_STARTUP_STATE = {"status": "starting"}


def _load_background():
    try:
        voice_proxy.status()
        load_all()
        _STARTUP_STATE["status"] = "ready" if ("llm" in M or LLM == "gemini") else "degraded"
        tts_warmup()
    except Exception as exc:
        ERR["startup"] = type(exc).__name__
        _STARTUP_STATE["status"] = "degraded"


@app.on_event("startup")
def _startup():
    """Lanse chajman modèl yo apa pou API a ka reponn pandan sa ap fèt."""
    threading.Thread(target=_load_background, name="belrekot-startup", daemon=True).start()


@app.get("/api/health")
def health():
    """Sante piblik: pa ekspoze non modèl, aparèy, kle oswa detay erè entèn."""
    required = ("llm" in M) if LLM == "makandal" else bool(os.getenv("GEMINI_API_KEY"))
    return {"status": _STARTUP_STATE["status"], "ready": bool(required),
            "voice_ready": bool(M.get("tts")) or voice_proxy.status()[0], "speech_ready": bool(M.get("asr")) or voice_proxy.status()[1], "disease_ready": bool(plant_disease.ready())}


# ------------------------------------------------------------------ chat (Makandal + zouti)
def generate(messages, max_new_tokens=180):
    """Génère une réponse avec Makandal (local) ; `messages` suit le format chat de transformers."""
    tok, model = M["tok"], M["llm"]
    ids = tok.apply_chat_template(messages, tools=TOOLS, add_generation_prompt=True, return_tensors="pt", return_dict=True)
    ids = {k: v.to(DEVICE) for k, v in ids.items()}
    out = model.generate(**ids, max_new_tokens=max_new_tokens, do_sample=False)
    return tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True).strip()


def makandal_turn(question, memory, steps_log):
    """Un tour avec Makandal : boucle d'appels d'outils (météo, calcul…) jusqu'à la réponse finale."""
    history = [{"role": "user", "content": question}]
    with torch.inference_mode():
        for _ in range(4):
            text = generate([{"role": "system", "content": system_prompt(memory, KNOWLEDGE)}] + history)
            words, calls = split_calls(text)
            if not calls:
                return words or "…"
            history.append({"role": "assistant", "content": words or FILLER, "tool_calls": [
                {"type": "function", "function": {"name": n, "arguments": json.dumps(a, ensure_ascii=False)}} for n, a in calls]})
            for n, a in calls:
                r = run_tool(n, a, memory, KNOWLEDGE)
                steps_log.append({"tool": n, "args": a, "result": r[:300]})
                history.append({"role": "tool", "content": r})
    return "Mwen pa rive jwenn yon repons. Eseye ankò."


# ------------------------------------------------------------------ cèvo Gemini (menm zouti + menm konesans)
GEMINI_RULES = """
Ou se Toma, asistan BèlRekòt la. Reponn toujou an kreyòl ayisyen natirèl, klè, modèn, avèk respè. Pale tankou yon teknisyen agrikòl ayisyen ki konn esplike bagay yo senp, pa tankou yon tradiktè. Sèvi ak « ou »; pa rele moun nan « ti zanmi ». Evite fransizasyon, mo teknik san eksplikasyon, ak fraz ki twò long.
Nan konvèsasyon vwa, reponn nan 2 a 3 fraz kout, san lis ni Markdown. Kòmanse ak repons ki pi itil la.
Premye fraz la reponn kesyon an dirèkteman, ak chif, non oswa peryòd ki nan fich la. Pa kontredi tèt ou, pa melanje de maladi, pa di sa fich la pa di.
Pou tan an kounye a, rele weather. Pou yon plant, sezon, rejyon oswa maladi, rele lookup_knowledge ANVAN ou reponn. Baze repons lan sou rezilta a; pa envante chif, dat, sezon, sentòm oswa tretman. Si fich la poko verifye, di sa epi konseye moun nan mande yon ajan agwonòm.
Pa janm bay non pestisid, dòz, melanj oswa enstriksyon pou itilize pwodwi chimik. Pa envante remèd lakay ni prezante yo kòm san danje otomatikman. Sèvi sèlman ak pratik ki nan fich la, avèk limit ak prekosyon li bay.
Fè diferans ant sa ou wè, sa ki posib, ak sa ki konfime. Pou foto fèy, dekri sa ki vizib; bay 1 a 3 posibilite sèlman si sa itil; di klèman foto a pa sifi pou konfime dyagnostik la.
Si fich la pa reponn kesyon an, di sa ou konnen san depase sous la epi konseye moun nan pale ak yon ajan agwonòm pou sa ki manke. Si ou pa konnen, di ou pa konnen.
Pou lajan, ekri « goud ». Pa ajoute inite ki pa nan sous la.
"""


def gemini_declarations():
    """tools.json (fòma OpenAI) -> functionDeclarations Gemini (pa aksepte 'null' nan type, ni additionalProperties)."""
    out = []
    for t in TOOLS:
        f = t["function"]; props, req = {}, []
        for k, v in f["parameters"].get("properties", {}).items():
            ty = v.get("type", "string"); nullable = isinstance(ty, list)
            props[k] = {"type": "string"}
            if not nullable and k in f["parameters"].get("required", []):
                req.append(k)
        d = {"name": f["name"], "description": f["description"][:600], "parameters": {"type": "object", "properties": props}}
        if req:
            d["parameters"]["required"] = req
        out.append(d)
    return out


def gemini_model_names():
    """Noms des modèles Gemini disponibles pour la clé (mis en cache)."""
    req = urllib.request.Request(f"{GEMINI_BASE}/models?pageSize=100", headers={"x-goog-api-key": os.getenv("GEMINI_API_KEY", "")})
    with urllib.request.urlopen(req, timeout=20) as r:
        return [m["name"].split("/")[-1] for m in json.load(r).get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]


GEMINI_TIMEOUT = float(os.getenv("GEMINI_TIMEOUT", "15"))   # segonn pa modèl (pi long si gen foto)
_CHAIN = {"names": None}


def flash_candidates(names):
    """Modèl 'flash' estab (san lite/image/tts/preview...), pi nouvo an premye."""
    bad = ("lite", "image", "tts", "live", "audio", "preview", "exp", "thinking", "8b", "robotics", "computer", "omni", "transcribe", "latest")
    ok = [n for n in names if n.startswith("gemini-") and "flash" in n and not any(b in n for b in bad)]
    return sorted(ok, key=lambda n: [int(x) for x in re.findall(r"\d+", n)], reverse=True)




DEFAULT_FALLBACK = "gemini-3.5-flash,gemini-flash-lite-latest,gemini-3.1-flash-lite"   # mezi nan Colab (22 nov): lite = vit, 3.5-flash = pi dousman men fyab


def gemini_chain():
    """Modèl pou eseye nan lòd: sa k konfigire a, lis GEMINI_FALLBACK (oswa defo a), apre sa lòt 'flash' disponib."""
    if _CHAIN["names"] is None:
        try:
            _CHAIN["names"] = gemini_model_names()
        except Exception:
            _CHAIN["names"] = []
    names = _CHAIN["names"]
    wanted = [m.strip() for m in os.getenv("GEMINI_FALLBACK", DEFAULT_FALLBACK).split(",") if m.strip()]
    wanted = [m for m in wanted if not names or m in names]
    auto = [m for m in flash_candidates(names) if m not in wanted][:2]
    chain = [GEMINI_MODEL] + wanted + auto
    return list(dict.fromkeys(chain))


THINK = {"ok": True}   # réflexion désactivée = réponse bien plus rapide ; si le modèle refuse ce réglage on le retire une fois pour toutes


def _no_think(body, model):
    if not THINK["ok"] or "flash" not in model:
        return body
    b = dict(body); g = dict(b.get("generationConfig") or {})
    # Gemini 3.x refuse thinkingBudget (400 « invalid argument ») : il utilise thinkingLevel ; la 2.5 garde thinkingBudget.
    g["thinkingConfig"] = {"thinkingLevel": "minimal"} if re.search(r"gemini-(3|flash-lite-latest|flash-latest)", model) else {"thinkingBudget": 0}
    b["generationConfig"] = g
    return b


def gemini_post(body):
    """Eseye modèl la; si l okipe (503/429/500), twò dousman (delè) oswa disparèt (404), pase nan pwochen an. Sa k mache a rete."""
    global GEMINI_MODEL
    t_start = time.time(); last = "pa gen eseye"
    for model in gemini_chain():
        if time.time() - t_start > 40:
            break
        req = urllib.request.Request(f"{GEMINI_BASE}/models/{model}:generateContent", data=json.dumps(_no_think(body, model)).encode(),
                                     headers={"Content-Type": "application/json", "x-goog-api-key": os.environ["GEMINI_API_KEY"]})
        try:
            with urllib.request.urlopen(req, timeout=GEMINI_TIMEOUT * (2 if '"inline_data"' in json.dumps(body)[:2000] else 1)) as r:
                data = json.load(r)
            if model != GEMINI_MODEL:
                print(f"gemini: {GEMINI_MODEL} pa reponn -> {model}")
                GEMINI_MODEL = model
            return data
        except urllib.error.HTTPError as e:
            last = f"Gemini {e.code} ({model}): {e.read().decode()[:300]}"
            if e.code == 400 and THINK["ok"] and "thinkingConfig" in json.dumps(_no_think(body, model)):   # le message 400 ne cite pas toujours « think » : on retire le réglage et on réessaie une fois
                THINK["ok"] = False; print("gemini: thinkingConfig refize, retire")
                return gemini_post(body)
            if e.code in (400, 401, 403):   # pwoblèm ak demann lan oswa kle a: chanje modèl pa ede
                raise RuntimeError(last)
            print("gemini:", last[:120])
        except Exception as e:   # timeout, rezo
            last = f"Gemini ({model}): {e}"
            print("gemini:", last[:120])
    raise RuntimeError(last)


def plain_ai(t):
    """Retire le Markdown (**, #, puces) : l'écran et la voix n'en veulent pas."""
    t = re.sub(r"```.*?```", " ", t or "", flags=re.S)
    t = re.sub(r"(\*\*|__|`)", "", t)
    t = re.sub(r"^\s*#{1,6}\s*", "", t, flags=re.M)
    t = re.sub(r"^\s*[*•-]\s+", "· ", t, flags=re.M)
    return re.sub(r"[ \t]+\n", "\n", t).strip()


def cut_sentence(t):
    """Réponse coupée par la limite de tokens : on s'arrête à la dernière phrase complète."""
    m = max(t.rfind(". "), t.rfind("! "), t.rfind("? "), t.rfind(".\n"))
    if t.endswith((".", "!", "?")):
        return t
    return t[:m + 1].strip() if m > 20 else t.rstrip(",;: ") + "."


def gemini_turn(question, memory, steps_log, image_b64=None, history=None, as_json=False):
    """Un tour avec Gemini : historique + question (+ photo), outils, ou réponse JSON seule si as_json."""
    parts = [{"text": question}]
    if image_b64:
        parts.insert(0, {"inline_data": {"mime_type": "image/jpeg", "data": image_b64}})
    contents = []
    for h in (history or [])[-6:]:
        t = str((h or {}).get("text", ""))[:400].strip()
        if t:
            contents.append({"role": "user" if h.get("role") == "user" else "model", "parts": [{"text": t}]})
    while contents and contents[0]["role"] != "user":
        contents.pop(0)
    if contents and contents[-1]["role"] == "user":
        contents.pop()                      # kesyon kounye a pran plas li
    contents.append({"role": "user", "parts": parts})
    system = system_prompt(memory, KNOWLEDGE) + "\n" + GEMINI_RULES
    if as_json:
        data = gemini_post({"system_instruction": {"parts": [{"text": system_prompt(memory, KNOWLEDGE) + "\n" + GEMINI_RULES + "\nPou dyagnostik sa a, reponn ak yon sèl objè JSON ki respekte estrikti aplikasyon an; pa ajoute lòt tèks deyò JSON la. Pa bay non pestisid."}]}, "contents": contents,
                            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1024, "responseMimeType": "application/json"}})
        cands = data.get("candidates") or []
        parts_ = (cands[0].get("content", {}).get("parts", []) if cands else [])
        return "".join(p["text"] for p in parts_ if "text" in p and not p.get("thought")).strip() or "{}"
    t_turn = time.time()
    for _ in range(5):
        if time.time() - t_turn > 50:
            return "Repons lan pran twòp tan. Eseye ankò."
        data = gemini_post({"system_instruction": {"parts": [{"text": system}]}, "contents": contents,
                            "tools": [{"function_declarations": gemini_declarations()}],
                            "generationConfig": {"temperature": 0.3, "maxOutputTokens": 500}})
        cands = data.get("candidates") or []
        if not cands or "content" not in cands[0]:
            return "Mwen pa rive jwenn yon repons. Eseye ankò."
        content = cands[0]["content"]
        calls = [p["functionCall"] for p in content.get("parts", []) if "functionCall" in p]
        if not calls:
            txt = plain_ai(" ".join(p["text"] for p in content.get("parts", []) if "text" in p and not p.get("thought")))
            if cands[0].get("finishReason") == "MAX_TOKENS" and txt:
                txt = cut_sentence(txt)
            return txt or "Mwen pa rive jwenn yon repons. Eseye ankò."
        contents.append(content)           # kenbe l tèl kèl (ak siyati refleksyon yo)
        resp = []
        for c in calls:
            r = run_tool(c["name"], c.get("args") or {}, memory, KNOWLEDGE)
            steps_log.append({"tool": c["name"], "args": c.get("args") or {}, "result": r[:300]})
            resp.append({"function_response": {"name": c["name"], "response": {"result": r}}})
        contents.append({"role": "user", "parts": resp})
    return "Mwen pa rive jwenn yon repons. Eseye ankò."


@app.get("/api/gemini_models")
def gemini_models(authorization: str | None = Header(default=None)):
    """Route de diagnostic admin; exige BELREKOT_ADMIN_TOKEN."""
    admin_token = os.getenv("BELREKOT_ADMIN_TOKEN", "")
    supplied = authorization.removeprefix("Bearer ") if authorization else ""
    if not admin_token or not hmac.compare_digest(supplied, admin_token):
        raise HTTPException(status_code=404, detail="Not found")
    req = urllib.request.Request(f"{GEMINI_BASE}/models?pageSize=100", headers={"x-goog-api-key": os.getenv("GEMINI_API_KEY", "")})
    with urllib.request.urlopen(req, timeout=20) as r:
        return {"models": [m["name"].split("/")[-1] for m in json.load(r).get("models", []) if "generateContent" in m.get("supportedGenerationMethods", [])]}


class Chat(BaseModel):
    prompt: str = ""              # ansyen fòma (gwo prompt la): sèlman pou foto / si q pa la
    q: str | None = None          # kesyon brit kiltivatè a (rekòmande)
    city: str | None = None
    lat: float | None = None            # pozisyon GPS telefòn lan (awondi), si itilizatè a otorize l
    lon: float | None = None
    jounal: list[str] | None = None     # dènye nòt nan jounal jaden an (sou telefòn lan), pou konsèy pèsonalize
    crop: str | None = None
    name: str | None = None             # non kiltivatè a (si li mete l), pou pèsonalize
    image_b64: str | None = None
    mode: str | None = None             # 'json' = dyagnostik foto: repons JSON, pa zouti, pa istwa
    history: list[dict] | None = None   # dènye echanj yo: [{'role':'user'|'toma','text':'...'}]


def claude_photo(c: Chat):
    """Analyse d'une photo avec Claude quand Gemini est absent (clé ANTHROPIC_API_KEY)."""
    import anthropic
    content = [{"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": c.image_b64}},
               {"type": "text", "text": c.prompt or c.q or "Gade foto sa a."}]
    r = anthropic.Anthropic().messages.create(
        model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5-5"), max_tokens=500,
        system=("Ou se Toma, asistan BèlRekòt la. Reponn sèlman an kreyòl ayisyen natirèl, klè ak kout. "
                "Dekri sèlman sa ki vizib nan foto a. Pa prezante yon ipotèz kòm dyagnostik ki sèten; bay 1 a 3 posibilite si sa nesesè, "
                "epi di foto a pa sifi pou konfime pwoblèm nan. Pa bay non pestisid, dòz, melanj oswa tretman chimik. "
                "Pa envante enfòmasyon. Pou ka grav oswa ensèten, konseye moun nan pale ak yon ajan agwonòm. "
                + glossary_prompt_rules() + " " + variation_prompt_rules()),
        messages=[{"role": "user", "content": content}])
    return r.content[0].text


def journal_facts(c: Chat):
    """Dernières notes du journal de jardin -> un fait de mémoire (au plus 8 lignes de 200 caractères)."""
    lines = [str(x).strip()[:200] for x in (c.jounal or [])[:8] if str(x).strip()]
    return ["Jounal jaden li (dènye nòt yo, sèvi ak yo pou konsèy pèsonalize): " + " | ".join(lines)] if lines else []


def name_facts(c: Chat):
    n = " ".join((c.name or "").split())[:24]
    return [f"Non kiltivatè a se {n}. Ou ka rele l konsa pafwa, pa nan chak fraz."] if n else []


def where_facts(c: Chat):
    """Fait(s) de mémoire sur l'endroit où se trouve l'utilisateur : GPS si présent, sinon la zone proche."""
    ok = c.lat is not None and c.lon is not None and -90 <= c.lat <= 90 and -180 <= c.lon <= 180
    if ok:
        near = f" (tou pre {c.city})" if c.city else ""
        return [f"Li nan pozisyon GPS telefòn lan{near}: lat={round(c.lat, 2)}, lon={round(c.lon, 2)}. "
                "Pou tan an kote l ye a, rele weather san place."]
    return [f"Li rete nan {c.city}"] if c.city else []


ANS_CACHE = {}; ANS_TTL = float(os.getenv("BELREKOT_ANS_TTL", "300"))   # menm kesyon + menm kontèks = menm repons, tousuit (5 min)


@app.post("/api/chat")
def chat(c: Chat):
    """Texte (+ photo, historique) -> réponse de Toma. mode='json' sert le diagnostic photo."""
    if LLM == "gemini":
        if not os.getenv("GEMINI_API_KEY"):
            return JSONResponse({"text": MISSING}, status_code=503)
        memory = name_facts(c) + journal_facts(c) + where_facts(c) + ([f"Plant li ap gade a se {c.crop}"] if c.crop else [])
        steps = []; t0 = time.time()
        ck = None
        if not c.image_b64 and c.mode != "json":
            ck = hashlib.sha1(json.dumps([(c.q or c.prompt or "").strip().lower(), memory, (c.history or [])[-4:]], ensure_ascii=False, default=str).encode()).hexdigest()
            hit = ANS_CACHE.get(ck)
            if hit and time.time() - hit[0] < ANS_TTL:
                return {"text": hit[1], "by": "gemini", "tools": [], "sec": 0, "cached": True}
        question = (c.q or c.prompt or "Gade foto sa a, kisa ki pase plant la?").strip()
        local = None
        if c.image_b64 and plant_disease.ready() and any(n in (c.crop or "").lower() for n in plant_disease.crop_names()):
            try:                                   # modèl lokal : yon endis pou Gemini (CPU, ~0,1 s) + montre l bay kliyan an
                local = plant_disease.predict(c.image_b64)
                question += " " + plant_disease.hint(local)
            except Exception as e:
                print("modèl maladi erè:", e)
        try:
            text = gemini_turn(question, memory, steps, c.image_b64, None if c.mode == "json" else c.history, c.mode == "json")
        except Exception as e:
            print("gemini erè:", e)
            es = str(e)
            if "429" in es or "RESOURCE_EXHAUSTED" in es or "quota" in es.lower():
                return JSONResponse({"text": "Asistan IA a resevwa twòp demann kounye a. Eseye ankò nan yon minit.", "error": es[:300]}, status_code=429)
            if "401" in es or "403" in es or "API key" in es:
                return JSONResponse({"text": "Kle IA a pa bon oswa li ekspire. Verifye GEMINI_API_KEY nan sèvè a.", "error": es[:300]}, status_code=503)
            return JSONResponse({"text": "Asistan IA a pa reponn kounye a. Eseye ankò nan kèk segonn.", "error": es[:300]}, status_code=502)
        if ck and text and not text.startswith(("Mwen pa rive", "Repons lan pran")) and not any(x["tool"] == "weather" for x in steps):
            if len(ANS_CACHE) > 300:
                ANS_CACHE.clear()
            ANS_CACHE[ck] = (time.time(), text)
        return {"text": text, "by": "gemini", "tools": steps, "sec": round(time.time() - t0, 1), **({"local": local} if local else {})}
    if c.image_b64:
        if os.getenv("ANTHROPIC_API_KEY"):
            return {"text": claude_photo(c), "by": "claude"}
        return {"text": "Mwen pa ka gade foto sou sèvè sa a. Dekri sa w wè a (koulè, tach, ti bèt) epi mwen ap eseye ede w.", "by": "none"}
    if "llm" not in M:
        return JSONResponse({"text": MISSING}, status_code=503)
    memory = name_facts(c) + journal_facts(c) + where_facts(c)
    if c.crop:
        memory.append(f"Plant li ap gade a se {c.crop}")
    steps = []
    t0 = time.time()
    with LOCK:
        text = makandal_turn((c.q or c.prompt).strip(), memory, steps)
    return {"text": text, "by": "makandal", "tools": steps, "sec": round(time.time() - t0, 1)}


# ------------------------------------------------------------------ tande (Oswald)
def decode_audio(raw: bytes):
    """Nenpòt fòma navigatè a (webm/ogg/mp4) -> float32 16 kHz mono, via ffmpeg."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", "pipe:0", "-t", str(ASR_MAX_S), "-f", "f32le", "-ac", "1", "-ar", "16000", "pipe:1"],
                       input=raw, capture_output=True, timeout=30)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode()[:200])
    return np.frombuffer(p.stdout, np.float32)


class Diag(BaseModel):
    image_b64: str


@app.post("/api/diagnose")
def diagnose(d: Diag):
    """Foto -> maladi plus probables (modèl lokal ONNX). 404 si modèl la pa enstale."""
    if not plant_disease.ready():
        return JSONResponse({"error": "modèl maladi pa disponib"}, status_code=404)
    try:
        res = plant_disease.predict(d.image_b64)
        if res is None:   # GPU déporté tombé et pas de modèle local : le client se rabat sur Gemini Vision
            return JSONResponse({"error": "modèl maladi pa disponib"}, status_code=404)
        return res
    except Exception as e:
        print("diagnose erè:", e)
        return JSONResponse({"error": "foto pa kapab li"}, status_code=400)


@app.post("/api/stt")
def stt(audio: UploadFile = File(...), lang: str = Form("ht")):
    """Audio -> texte (Oswald). Fonction synchrone : FastAPI la lance dans un fil, le serveur reste libre."""
    if "asr" not in M:
        if voice_proxy.available():   # serveur léger : dictée confiée au GPU (Colab) ; sinon l'app se rabat sur le micro du navigateur
            try:
                raw = audio.file.read(MAX_AUDIO + 1)[:MAX_AUDIO]
                body, ct = voice_proxy.multipart({"lang": lang}, "audio", audio.filename or "a.webm", audio.content_type or "audio/webm", raw)
                out, _ = voice_proxy.forward("/api/stt", body, {"Content-Type": ct}, voice_proxy.TIMEOUT_STT)
                return JSONResponse(json.loads(out.decode()))
            except Exception as e:
                print("voix GPU (stt) pa reponn:", type(e).__name__)
        return JSONResponse({"text": "", "error": "Oswald pa chaje"}, status_code=503)
    try:
        pcm = decode_audio(audio.file.read(MAX_AUDIO + 1)[:MAX_AUDIO])
    except Exception as e:
        return JSONResponse({"text": "", "error": f"ffmpeg: {e}"}, status_code=400)
    if len(pcm) < 4000:
        return {"text": ""}
    t0 = time.time()
    with LOCK:
        text = M["asr"].transcribe(pcm)
    return {"text": text, "sec": round(time.time() - t0, 1)}


# ------------------------------------------------------------------ pale (Fatiman)
class Say(BaseModel):
    text: str
    voice: str | None = None


TTS_FMT = os.environ.get("BELREKOT_TTS_FMT", "mp3").lower()  # "mp3" (defo) oswa "wav"


def wav_to_mp3(pcm16, rate, kbps=40):
    """PCM int16 mono -> MP3 via ffmpeg. Si ffmpeg pa mache, retounen None (nou voye WAV)."""
    try:
        p = subprocess.run(["ffmpeg", "-v", "error", "-f", "s16le", "-ar", str(rate), "-ac", "1", "-i", "pipe:0",
                            "-codec:a", "libmp3lame", "-b:a", f"{kbps}k", "-f", "mp3", "pipe:1"],
                           input=pcm16.tobytes(), capture_output=True, timeout=30)
        return p.stdout if p.returncode == 0 and len(p.stdout) > 100 else None
    except Exception:
        return None


# Kach: menm fraz = menm son, san rejenere (LRU an memwa + disk, ki siviv rekòmanse Colab nan sesyon an)
import hashlib
from collections import OrderedDict
TTS_DIR = Path(os.getenv("BELREKOT_TTS_CACHE", "/tmp/belrekot_tts")); TTS_DIR.mkdir(parents=True, exist_ok=True)
TTS_MEM = OrderedDict(); TTS_MEM_MAX = 300
TTS_LOCK = threading.Lock()
WARM_PHRASES = ["Bonjou! Mwen se Toma. Ki jan m ka ede w?", "M ap chèche enfòmasyon an pou ou.", "Mwen pa byen tande sa ou di a. Eseye ankò.",
                "Mwen pa gen ase enfòmasyon pou m reponn avèk presizyon. Mande yon ajan agwonòm pou ede w.",
                "Pa gen koneksyon entènèt kounye a. Eseye ankò pita.", "Mèsi. Pase yon bon jounen.", "Wi, mwen la.", "Ou ka poze yon lòt kesyon."]


def tts_key(text, voice, fmt):
    return hashlib.sha1(f"{voice}|{fmt}|{text}".encode("utf8")).hexdigest()


def tts_render(text, voice):
    """Retounen (octets, media_type) oswa None. Kach an premye; modèl la sèlman si fraz la nouvo."""
    from fatiman import SAMPLE_RATE
    from scipy.io import wavfile
    key = tts_key(text, voice, TTS_FMT)
    with TTS_LOCK:
        hit = TTS_MEM.get(key)
        if hit:
            TTS_MEM.move_to_end(key); return hit
    disk = TTS_DIR / key
    if disk.exists():
        try:
            b = disk.read_bytes(); out = (b, "audio/mpeg" if TTS_FMT == "mp3" and b[:3] != b"RIF" else "audio/wav")
            with TTS_LOCK:
                TTS_MEM[key] = out
            return out
        except Exception:
            pass
    with LOCK:  # yon sèl modèl nan yon fwa; si yon lòt demann te jis fè menm fraz la, li deja nan kach
        with TTS_LOCK:
            hit = TTS_MEM.get(key)
        if hit:
            return hit
        pcm = M["tts"].speak(text, voice)
    if not len(pcm):
        return None
    pcm16 = (np.clip(pcm, -1, 1) * 32767).astype(np.int16)
    mp3 = wav_to_mp3(pcm16, SAMPLE_RATE) if TTS_FMT == "mp3" else None   # ffmpeg deyò LOCK: pa bloke pwochen fraz la
    if mp3:
        out = (mp3, "audio/mpeg")
    else:
        buf = io.BytesIO(); wavfile.write(buf, SAMPLE_RATE, pcm16); out = (buf.getvalue(), "audio/wav")
    with TTS_LOCK:
        TTS_MEM[key] = out
        while len(TTS_MEM) > TTS_MEM_MAX:
            TTS_MEM.popitem(last=False)
    try:
        disk.write_bytes(out[0])
    except Exception:
        pass
    return out


def tts_warmup():
    """Apre chajman: yon premye pasaj chofe ONNX, epi pre-jenere fraz komen yo (an background, ba priyorite)."""
    if "asr" in M:
        try:   # premier passage à vide : évite le surcoût de la 1re vraie transcription
            with LOCK:
                M["asr"].transcribe(np.zeros(16000, np.float32))
        except Exception as e:
            print("warmup ASR echwe:", e)
    if "tts" not in M:
        return
    try:
        for t in WARM_PHRASES:
            tts_render(t[:600], VOICE)
        print("Fatiman chofe, kach pare:", len(TTS_MEM), "fraz")
    except Exception as e:
        print("warmup TTS echwe:", e)


@app.post("/api/tts")
def tts(s: Say):
    """Texte -> audio (Fatiman), MP3 40 kb/s par défaut, WAV en repli. Kach sou chak fraz."""
    if "tts" not in M:
        if voice_proxy.available():   # serveur léger : voix confiée au GPU (Colab) ; sinon l'app se rabat sur la voix du téléphone
            try:
                payload = {"text": s.text[:600].strip()}
                if s.voice:
                    payload["voice"] = s.voice
                out, ct = voice_proxy.forward("/api/tts", json.dumps(payload).encode(), {"Content-Type": "application/json"}, voice_proxy.TIMEOUT_TTS)
                return Response(out, media_type=ct, headers={"Cache-Control": "private, max-age=300"})
            except Exception as e:
                print("voix GPU (tts) pa reponn:", type(e).__name__)
        return JSONResponse({"error": "Fatiman pa chaje"}, status_code=503)
    from fatiman import VOICES
    r = tts_render(s.text[:600].strip(), s.voice if s.voice in VOICES else VOICE)
    if not r:
        return JSONResponse({"error": "pa gen son"}, status_code=422)
    return Response(r[0], media_type=r[1], headers={"Cache-Control": "private, max-age=300"})


# ------------------------------------------------------------------ paj la (menm orijin: mikwo mande HTTPS oswa localhost)
@app.get("/", response_class=HTMLResponse)
@app.get("/index.html", response_class=HTMLResponse)
def home():
    """Sert app/index.html pour que l'app et l'API partagent la même adresse (HTTPS requis pour le micro)."""
    html = (APP_DIR / "index.html").read_text(encoding="utf-8")
    return HTMLResponse(html.replace("<head>", "<head><script>window.BELREKOT_API=''</script>", 1), headers={"Cache-Control": "no-cache, must-revalidate"})


@app.get("/sw.js")
def sw_js():
    """Service worker: jamè nan kachèt HTTP, pou nouvo vèsyon an rive tousuit."""
    return Response((APP_DIR / "sw.js").read_text(encoding="utf-8"), media_type="application/javascript", headers={"Cache-Control": "no-cache, must-revalidate"})


app.mount("/", StaticFiles(directory=APP_DIR), name="static")
