"""Diksyonè agwonomi BèlRekòt pou lokalizasyon repons Toma.

Diksyonè a se yon referans editoryal; li pa ranplase done agronomik ni validasyon ekspè.
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY_PATH = ROOT / "data" / "diksyonè_agwonomi_ht.json"


def _normalize(value):
    value = unicodedata.normalize("NFKD", str(value or "").lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return " ".join(re.findall(r"[a-z0-9]+", value))


def load_glossary():
    """Chaje diksyonè a; leve erè klè si fichye a pa disponib oswa li pa valab."""
    data = json.loads(GLOSSARY_PATH.read_text(encoding="utf-8"))
    terms = data.get("tèm", [])
    if not isinstance(terms, list):
        raise ValueError("Fòma diksyonè a pa valab: 'tèm' dwe yon lis.")
    return terms


GLOSSARY = load_glossary()


def glossary_matches(question, limit=3):
    """Retounen tèm ki parèt dirèkteman nan kesyon an; pa fè ranplasman otomatik."""
    q = _normalize(question)
    if not q:
        return []
    matches = []
    for item in GLOSSARY:
        term = _normalize(item.get("tèm"))
        recommended = _normalize(item.get("fòm_rekòmande"))
        candidates = {x for x in (term, recommended) if x}
        if any(re.search(r"(?:^| )" + re.escape(candidate) + r"(?:$| )", q) for candidate in candidates):
            matches.append(item)
    # Tèm ki gen plis mo yo pi espesifik; kenbe lòd diksyonè a pou egalite.
    matches.sort(key=lambda item: len(_normalize(item.get("tèm", "")).split()), reverse=True)
    return matches[:limit]


def glossary_prompt_rules():
    """Règ kout pou tout modèl ki sèvi ak Toma."""
    return (
        "RÈG DIKSYONÈ: BèlRekòt gen yon diksyonè agwonomi kreyòl ofisyèl nan baz pwojè a. "
        "Lè zouti lookup_knowledge bay yon seksyon [Diksyonè: ...], swiv fòm rekòmande a ak definisyon li; "
        "pa ranplase tèm yo ak sinonim pa w. Pa fè ranplasman mo otomatik ki ta chanje sans teknik la. "
        "Si yon tèm pa klè, esplike l an kreyòl senp. Diksyonè a se yon gid vokabilè, li pa prèv pou yon dyagnostik oswa tretman."
    )
