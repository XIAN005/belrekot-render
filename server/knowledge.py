"""Fich plant yo ak rejyon yo kòm « konesans » pou zouti lookup_knowledge (menm fòma ak Klara: '### Tit' + tèks).

Pa gen anyen ki envante: tèks la soti dirèkteman nan data/cultures_ht.json ak data/belrekot_db_ht.json.
"""
import json
import os

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
READY = {"Ananas", "Arachide", "Arbre à pain (lam veritab)", "Canne à sucre", "Chou", "Haricot", "Igname", "Manioc", "Maïs", "Oignon", "Patate douce", "Pois d’Angole (pois Congo)", "Riz", "Sorgho", "Taro / macabo (malanga)", "Tomate"}
FIELDS = [("Klima_tanperati", "Klima"), ("Lapli_dlo", "Dlo"), ("Te", "Tè"), ("Miltiplikasyon_mete_nan_te", "Plante"),
          ("Dansite", "Dansite"), ("Sik_dire", "Sik"), ("Pwen_atansyon", "Atansyon"),
          ("Maladi_ravageurs_prensipal", "Maladi"), ("Tretman_mwayen_lit", "Tretman"),
          ("Randman_endikatif", "Rekòt"), ("Lyen_ak_Ayiti", "Nan Ayiti")]
CAP = 260 if os.getenv("BELREKOT_LLM", "gemini") == "makandal" else 520   # Makandal (1B) bezwen tèks kout; Gemini ka li plis


def _cut(t, n=CAP):
    """Coupe un texte à CAP caractères, à la fin d'une phrase si possible."""
    t = " ".join(str(t).split())
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"


def build():
    """Construit le texte de connaissances (une ligne par plante) donné au modèle."""
    items = []
    for c in json.load(open(os.path.join(DATA, "cultures_ht.json"), encoding="utf-8")):
        lines = [f"{lab}: {_cut(c[k])}" for k, lab in FIELDS if str(c.get(k, "")).strip() not in ("", "—")]
        if c["Culture_fr"] not in READY:
            lines.insert(0, "Fich sa a poko verifye: di moun nan pou l mande yon ajan agwonòm.")
        title = f"Plant {c['Kilti']} ({c['Culture_fr']})"
        items.append({"title": title, "text": "\n".join(lines)})
    db = json.load(open(os.path.join(DATA, "belrekot_db_ht.json"), encoding="utf-8"))
    for r in db["regions"]:
        items.append({"title": f"Rejyon {r['ht']}", "text": f"{r['saisons_ht']} {r['note_ht']} Siklòn: {r['cyclones_ht']}."})
    for r in db["climat_regles"]:
        items.append({"title": "Règ klima " + r["id"], "text": r["texte_ht"]})
    for r in db.get("dyagnostik_pwoblem", []):
        items.append({"title": "Pwoblèm: " + r["kategori_ht"], "text": f"Sentòm: {r['sentom_ht']}\nTès: {r['tes_teren_ht']}\nKisa pou fè: {r['aksyon_ak_prevansyon_ht']}"})
    for r in db.get("pratik_pwoteksyon_san_pwodui_chimik", []):
        items.append({"title": "Pratik: " + r["tit_ht"], "text": f"{r['objektif_ht']}\n{r['metod_teren_ht']}\nLimit: {r['limit_ak_prekosyon_ht']}"})
    for r in db.get("jesyon_fetilite_te", []):
        if r["id"] == "angre_chimik_ak_chaj":   # quantités d'engrais chimiques : pas de dose donnée par Toma
            continue
        items.append({"title": "Tè: " + r["tit_ht"], "text": f"{r['objektif_ht']}\n{r['metod_ak_chif_ht']}\nLimit: {r['limit_ak_prekosyon_ht']}"})
    return [i for i in items if i["text"].strip()]


KNOWLEDGE = build()
