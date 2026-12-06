"""Zouti Klara/Makandal pou BèlRekòt: kopi san chanjman nan app.py a (The Trio Serie, jsbeaudry),
san Gradio ni ZeroGPU. Se EGZAKTEMAN zouti Makandal te aprann (tools.json): tan an dirèk, lè, ansiklopedi,
rechèch, kalkil, memwa, ak konesans (lookup_knowledge). Nou mete fich plant yo kòm « konesans ».
"""
import ast
import json
import time
import math
import re
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo

from glossary import glossary_matches, glossary_prompt_rules
from variation import variation_matches, variation_prompt_rules

import os

# Prompt Makandal v2 te aprann: "Ou rele Klara. ...". Nou chanje non an pou Toma; si repons yo vin mwens bon,
# mete BELREKOT_PERSONA=klara pou retounen sou prompt orijinal la.
INSTRUCTIONS = ("Ou rele Klara. Ou se yon asistan vwa ki pale kreyòl ayisyen.\n" if os.getenv("BELREKOT_PERSONA") == "klara" else
                "Ou se Toma, asistan BèlRekòt la pou kiltivatè ayisyen. Pale toujou an kreyòl ayisyen natirèl, klè, kout, avèk respè ak chalè. Sonnen tankou yon teknisyen agrikòl ki konn esplike bagay yo senp; pa sonnen tankou yon tradiksyon. Sèvi ak « ou », pa rele moun nan « ti zanmi ». Pa fè blag sou pwoblèm moun. Pa pretann ou se moun. Konsève non syantifik yo, men esplike tèm teknik yo an kreyòl senp. Baze konsèy sou fich ak zouti BèlRekòt yo; pa envante chif, dat, sentòm, tretman oswa dyagnostik. Si ou pa sèten oswa enfòmasyon an manke, di sa. Pa janm bay non pestisid, dòz oswa melanj pwodwi chimik. Pou pwoblèm grav oswa ka ki pa klè, konseye moun nan pale ak yon ajan agwonòm. Nan repons vwa, sèvi ak 2 a 3 fraz kout, san lis.\n")
FILLER = "Kite m gade sa."
# ---------------------------------------------------------------- the tools, as Klara has them

AGENT = "Klara/1.0 (Kreyòl voice assistant; https://github.com/jsbeaudry/kreyol-offline)"
PLACES = {
    "pòtoprens": (18.5392, -72.3350), "port-au-prince": (18.5392, -72.3350),
    "okap": (19.7570, -72.2040), "cap-haïtien": (19.7570, -72.2040),
    "gonayiv": (19.4500, -72.6833), "jakmèl": (18.2341, -72.5347), "jacmel": (18.2341, -72.5347),
    "okay": (18.1970, -73.7460), "jeremi": (18.6500, -74.1167),
    "ench": (19.1439, -72.0025), "miyami": (25.7617, -80.1918),
    "monreyal": (45.5019, -73.5674), "nouyòk": (40.7128, -74.0060),
}
SKY = {
    0: "syèl la klè", 1: "prèske klè", 2: "gen kèk nyaj", 3: "syèl la kouvri",
    45: "gen bouya", 48: "gen bouya ki glase",
    51: "gen yon ti farinay", 53: "gen farinay", 55: "gen anpil farinay",
    61: "lapli ap tonbe tou dousman", 63: "lapli ap tonbe", 65: "gen gwo lapli",
    71: "lanèj ap tonbe", 73: "lanèj ap tonbe", 75: "gen anpil lanèj",
    80: "gen lapli pa bouton", 81: "gen lapli", 82: "gen gwo lapli",
    95: "gen yon loraj", 96: "gen yon loraj ak lagrèl", 99: "gen yon gwo loraj ak lagrèl",
}
DAYS = ["lendi", "madi", "mèkredi", "jedi", "vandredi", "samdi", "dimanch"]
MONTHS = ["janvye", "fevriye", "mas", "avril", "me", "jen", "jiyè", "out", "septanm", "oktòb", "novanm", "desanm"]


_HTTP_CACHE = {}   # url -> (ts, data) : move tan / jeokodaj ; 15 min, et ancienne valeur servie sur 429


def _get_json(url, timeout=12):
    """GET JSON avec délai ; cache 15 min pour open-meteo, repli sur l'ancienne valeur si l'API est saturée (429)."""
    cacheable = "open-meteo" in url
    hit = _HTTP_CACHE.get(url) if cacheable else None
    if hit and time.time() - hit[0] < 900:
        return hit[1]
    request = urllib.request.Request(url, headers={"User-Agent": AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            data = json.load(response)
    except urllib.error.HTTPError as e:
        if e.code == 429 and hit:
            return hit[1]      # meilleur que rien : même une valeur un peu ancienne
        raise
    if cacheable:
        if len(_HTTP_CACHE) > 200:
            _HTTP_CACHE.clear()
        _HTTP_CACHE[url] = (time.time(), data)
    return data


def _wikipedia(topic, lang="ht"):
    """Résumé Wikipedia (créole, puis français, puis anglais)."""
    api = f"https://{lang}.wikipedia.org/w/api.php?"
    found = _get_json(api + urllib.parse.urlencode(
        {"action": "query", "format": "json", "list": "search", "srsearch": topic, "srlimit": 1}))
    hits = (found.get("query") or {}).get("search") or []
    if not hits:
        return None
    page = _get_json(api + urllib.parse.urlencode(
        {"action": "query", "format": "json", "prop": "extracts", "exintro": 1, "explaintext": 1,
         "redirects": 1, "titles": hits[0]["title"]}))
    for entry in ((page.get("query") or {}).get("pages") or {}).values():
        text = (entry.get("extract") or "").strip()
        if text:
            return f'{entry.get("title")}: {text[:700]}'
    return None


def _remembered_place(memory):
    """Dernier lieu connu cité dans les faits mémorisés (sert à la météo sans repréciser la ville)."""
    for fact in reversed(memory):
        for word in re.findall(r"[\w'òèàéê]+", fact.lower()):
            if word in PLACES:
                return word
    return None


GPS = re.compile(r"lat=(-?\d+(?:\.\d+)?), lon=(-?\d+(?:\.\d+)?)")


def _gps(memory):
    """Position GPS du téléphone (lat, lon) si un fait de mémoire en contient une, sinon None."""
    for fact in reversed(memory):
        m = GPS.search(fact)
        if m:
            return float(m.group(1)), float(m.group(2))
    return None


def weather(place, memory):
    """Météo actuelle (Open-Meteo ; OPEN_METEO_URL / OPEN_METEO_KEY).
    Sans lieu précisé : position GPS du téléphone, sinon la zone proche mémorisée, sinon Port-au-Prince."""
    wanted, here = place, None
    if not (wanted or "").strip() or wanted.strip().lower() in ("isit", "isit la", "kote m ye", "la"):
        here = _gps(memory)
        wanted = "kote w ye a" if here else (_remembered_place(memory) or "Pòtoprens")
    try:
        key = wanted.strip().lower()
        if here:
            name, (lat, lon) = wanted, here
        elif key in PLACES:
            name, (lat, lon) = wanted.strip(), PLACES[key]
        else:
            first = (_get_json("https://geocoding-api.open-meteo.com/v1/search?"
                               + urllib.parse.urlencode({"name": wanted, "count": 1})).get("results") or [None])[0]
            if not first:
                return f"Mwen pa jwenn kote ki rele {wanted}."
            name, lat, lon = first["name"], first["latitude"], first["longitude"]
        _q = {"latitude": lat, "longitude": lon, "current": "temperature_2m,relative_humidity_2m,weather_code", "timezone": "auto"}
        if os.getenv("OPEN_METEO_KEY"):
            _q["apikey"] = os.environ["OPEN_METEO_KEY"]
        now = _get_json(os.getenv("OPEN_METEO_URL", "https://api.open-meteo.com").rstrip("/") + "/v1/forecast?" + urllib.parse.urlencode(_q)).get("current") or {}
        if now.get("temperature_2m") is None:
            return f"Mwen pa ka jwenn tan an pou {name} kounye a."
        parts = [f"Nan {name} li fè {round(now['temperature_2m'])} degre"]
        if SKY.get(now.get("weather_code")):
            parts.append(SKY[now["weather_code"]])
        if now.get("relative_humidity_2m") is not None:
            parts.append(f"imidite a se {round(now['relative_humidity_2m'])}%")
        return ", ".join(parts) + "."
    except Exception as error:
        print("weather failed:", error)
        return f"Mwen pa ka jwenn tan an pou {wanted} kounye a."


def current_time(place):
    """Date et heure d'un lieu (Haïti par défaut ; Miami, Montréal, Paris…)."""
    key = (place or "").strip().lower()
    zone = ZoneInfo("America/Port-au-Prince")
    if key in ("miyami", "nouyòk", "new york", "miami", "nueva york"):
        zone = ZoneInfo("America/New_York")
    elif key in ("monreyal", "montreal", "montréal"):
        zone = ZoneInfo("America/Toronto")
    elif key in ("pari", "paris", "frans"):
        zone = ZoneInfo("Europe/Paris")
    now = datetime.now(zone)
    return f"Jodi a se {DAYS[now.weekday()]} {now.day} {MONTHS[now.month - 1]} {now.year}, epi li {now.hour}:{now.minute:02d}."


def encyclopedia(topic):
    """Article Wikipedia résumé."""
    try:
        return (_wikipedia(topic, "ht") or _wikipedia(topic, "fr") or _wikipedia(topic, "en")
                or f"Mwen pa jwenn anyen sou {topic}.")
    except Exception as error:
        print("encyclopedia failed:", error)
        return f"Mwen pa ka chèche sou {topic} kounye a."


def search_web(query):
    # Klara searches with Exa when the machine has it, and falls back to Wikipedia; this Space has only the fallback.
    """Recherche d'articles Wikipedia (pas tout le web)."""
    try:
        return _wikipedia(query) or _wikipedia(query, "en") or "Mwen pa jwenn anyen sou sa."
    except Exception as error:
        print("search failed:", error)
        return "Mwen pa ka chèche sou entènèt kounye a."


_OPS = {"Add": lambda a, b: a + b, "Sub": lambda a, b: a - b, "Mult": lambda a, b: a * b,
        "Div": lambda a, b: a / b, "FloorDiv": lambda a, b: a // b, "Mod": lambda a, b: a % b,
        "Pow": lambda a, b: a ** b}


def calculate(expression):
    """Calcul arithmétique sûr (pas d'eval libre)."""
    def ev(node):
        """Évalue un noeud d'expression arithmétique."""
        if isinstance(node, ast.Expression):
            return ev(node.body)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
            return node.value
        if isinstance(node, ast.BinOp) and type(node.op).__name__ in _OPS:
            left, right = ev(node.left), ev(node.right)
            if isinstance(node.op, ast.Pow) and abs(right) > 12:
                raise ValueError("exponent too large")
            return _OPS[type(node.op).__name__](left, right)
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.USub, ast.UAdd)):
            value = ev(node.operand)
            return -value if isinstance(node.op, ast.USub) else value
        raise ValueError("not arithmetic")
    try:
        text = expression.replace(",", "").replace("×", "*").replace("÷", "/").replace("%", "/100")
        value = ev(ast.parse(text, mode="eval"))
        return str(int(value)) if float(value).is_integer() else str(round(value, 4))
    except Exception as error:
        return f"error: {error}"


def remember(fact, memory):
    """Garde un fait pour la session (non persistant)."""
    fact = " ".join((fact or "").split())
    if len(fact) < 4:
        return "Sa twò kout pou m sonje l."
    if fact.lower() in (f.lower() for f in memory):
        return "Mwen te deja konnen sa, mwen mete l ajou."
    memory.append(fact)
    return "Mwen sonje sa."


def forget(about, memory):
    """Oublie un fait de la session."""
    words = (about or "").lower()
    dropped = [f for f in memory if words and words in f.lower()]
    for f in dropped:
        memory.remove(f)
    if not dropped:
        return f"Mwen pa t gen anyen sou {about}."
    return "Mwen bliye sa." if len(dropped) == 1 else f"Mwen bliye {len(dropped)} bagay sou sa."


def _words(text):
    """Mots significatifs d'une phrase."""
    text = unicodedata.normalize("NFKD", text.lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    return re.findall(r"[a-z0-9]{3,}", text)




def lookup_knowledge(question, items):
    """Cherche dans les fiches de plantes (mots-clés)."""
    bags = [_words(e["title"] + " " + e["text"]) for e in items]
    df = {}
    for bag in bags:
        for w in set(bag):
            df[w] = df.get(w, 0) + 1
    q, scored = set(_words(question)), []
    for e, bag in zip(items, bags):
        counts = {}
        for w in bag:
            if w in q:
                counts[w] = counts.get(w, 0) + 1
        score = sum((1 + math.log(c)) * math.log(1 + len(bags) / df[w]) for w, c in counts.items())
        if score > 0:
            scored.append((score, e))
    scored.sort(key=lambda s: s[0], reverse=True)
    # Bay fich agrikòl ki pi enpòtan yo an premye, epi ajoute tèm diksyonè ki parèt
    # dirèkteman nan kesyon an. Diksyonè a pa ranplase fich agronomik yo.
    sections = [f"[{e['title']}]\n{e['text']}" for _, e in scored[:3]]
    for variation in variation_matches(question, limit=3):
        examples = "; ".join(variation.get("egzanp_ki_dokimante", []))
        standard = "; ".join(variation.get("fòm_estanda", []))
        regional = "; ".join(variation.get("fòm_rejyonal", []))
        sections.append(
            f"[Varyasyon lengwistik: {variation['id']}]\n"
            f"Konsèp: {variation['konsèp']}. Zòn kote sous yo dokimante l: {variation['zòn']}.\n"
            f"Fòm estanda: {standard}. Fòm rejyonal dokimante: {regional}.\n"
            f"Egzanp: {examples}. Règ: {variation['règ_toma']}"
        )
    for term in glossary_matches(question, limit=2):
        sections.append(
            f"[Diksyonè: {term['tèm']}]\n"
            f"Fòm rekòmande: {term['fòm_rekòmande']}.\n"
            f"Definisyon: {term['definisyon_senp']}\n"
            f"Prekosyon vokabilè: {term['evite_oswa_prese']}\n"
            f"Egzanp: {term['egzanp_itilizasyon']}"
        )
    if not sections:
        return "Pa gen anyen sou sa nan konesans yo. Di moun nan ou pa konnen."
    return "\n\n".join(sections)


def run_tool(name, args, memory, knowledge):
    """Exécute l'outil demandé par le modèle avec ses arguments."""
    if name == "weather":
        return weather(args.get("place", ""), memory)
    if name == "current_time":
        return current_time(args.get("place", ""))
    if name == "encyclopedia":
        return encyclopedia(args.get("topic", ""))
    if name == "search_web":
        return search_web(args.get("query", ""))
    if name == "calculate":
        return calculate(str(args.get("expression", "")))
    if name == "remember":
        return remember(args.get("fact", ""), memory)
    if name == "forget":
        return forget(args.get("about", ""), memory)
    if name == "lookup_knowledge":
        return lookup_knowledge(args.get("question", ""), knowledge)
    return "error: unknown tool"


# ---------------------------------------------------------------- the prompt, as Klara builds it

def system_prompt(memory, knowledge):
    """Consigne système de Toma + mémoire + fiches."""
    text = INSTRUCTIONS + ("\nRÈG REPONS: Kòmanse ak sa ki pi itil la. Sèvi ak mo senp ak fraz kout. Pa repete kesyon an. Pa itilize Markdown nan repons vwa. Si ou pa gen ase enfòmasyon, poze yon sèl kesyon ki pi itil oswa esplike limit la. Lè kesyon an konsène yon plant, maladi, sezon oswa rejyon, sèvi ak lookup_knowledge anvan ou bay konsèy. Pa janm prezante yon ipotèz kòm yon dyagnostik ki sèten.\n")
    text += "\n" + glossary_prompt_rules() + "\n" + variation_prompt_rules() + "\n"
    if memory:
        text += ("\nSa ou konnen sou moun w ap pale ak li, soti nan lòt konvèsasyon:\n"
                 + "\n".join(f"- {f}" for f in memory)
                 + "\nSèvi ak sa san di ou sonje l, tankou yon moun ki konnen yon lòt moun. Si yon bagay chanje, rele "
                   "forget epi remember ankò.\n")
    if knowledge:
        text += ("\n\nKONESANS OU TE RESEVWA. Sèvi ak li pou reponn kesyon sou sijè sa yo, epi pa envante anyen ki pa "
                 "ladan l: si repons lan pa la, di ou pa konnen. Li ka ekri nan nenpòt lang, men reponn an kreyòl.\n"
                 f"Gen twòp pou mete isit la, men ou gen konesans sou: {'; '.join(e['title'] for e in knowledge)}. "
                 "Lè yon kesyon gen rapò ak youn ladan yo, rele lookup_knowledge ak kesyon an anvan ou reponn.")
    return text


CALL = re.compile(r"<tool_call>(.*?)</tool_call>", re.S)


def split_calls(text):
    """The words before the first <tool_call>, and the calls as (name, arguments)."""
    calls = []
    for raw in CALL.findall(text):
        try:
            data = json.loads(raw)
            args = data.get("arguments") or {}
            calls.append((data["name"], args if isinstance(args, dict) else json.loads(args)))
        except Exception:
            continue
    return text.split("<tool_call>")[0].strip(), calls
