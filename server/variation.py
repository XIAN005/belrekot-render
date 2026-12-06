"""Rekonesans varyasyon lengwistik kreyòl ayisyen ki dokimante.

Modil sa a sèvi pou konprann fòm oral/rejyonal; li pa chanje tèks itilizatè a
ni li pa eseye idantifye depatman yon moun apati lang li.
"""
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "varyasyon_lengwistik_ht.json"


def _normalize(value):
    value = unicodedata.normalize("NFKD", str(value or "").lower())
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    return " ".join(re.findall(r"[a-z0-9]+", value))


def load_variations():
    data = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    if len(data.get("depatman", [])) != 10:
        raise ValueError("Baz varyasyon an dwe dokimante 10 depatman yo.")
    return data


DATA = load_variations()
VARIATIONS = DATA["varyasyon"]


def variation_matches(text, limit=4):
    """Jwenn fòm rejyonal ki parèt kòm fraz oswa ekspresyon ase espesifik."""
    normalized = _normalize(text)
    if not normalized:
        return []
    found = []
    for item in VARIATIONS:
        patterns = [_normalize(x) for x in item.get("rekonesans_fraz", [])]
        patterns = [p for p in patterns if len(p) >= 5]
        if any(re.search(r"(?:^| )" + re.escape(p) + r"(?:$| )", normalized) for p in patterns):
            found.append(item)
    return found[:limit]


def variation_prompt_rules():
    return (
        "RÈG VARYASYON LENGWISTIK: Kreyòl ayisyen gen varyasyon rejyonal, sosyal ak selon kontèks. "
        "Si zouti konesans lan bay yon seksyon [Varyasyon lengwistik: ...], konprann fòm itilizatè a san rele l fot, "
        "san pase l nan betiz, epi san mande l chanje fason li pale. Varyasyon yo se endis pou konprann, "
        "yo pa pèmèt ou devine depatman oswa idantite moun nan. Reponn an kreyòl ekri estanda BèlRekòt la, "
        "sof si moun nan mande klèman yon lòt rejis. Pa envante varyasyon agrikòl rejyonal: si pa gen prèv nan baz la, "
        "di mo lokal la bezwen validasyon. Pa konfonn yon varyant lang ak yon sentòm oswa yon non plant.")
