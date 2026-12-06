#!/usr/bin/env python3
"""Vérifie avant la démo : python3 tools/check.py
 1. app/index.html est bien à jour par rapport à src/BelRekot.html (sinon : python3 build.py)
 2. le service worker a une version de cache
 3. les données actives (celles que lit le serveur) existent et sont lisibles
 4. le serveur compile
Code de sortie 1 si un point est rouge."""
import json, os, py_compile, re, sys
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ICI)
import build
bad = 0
def ok(c, m):
    global bad; print(("✅ " if c else "❌ ") + m); bad += (not c)
_, attendu = build.construire()
actuel = open(build.SORTIE, encoding="utf-8").read() if os.path.exists(build.SORTIE) else ""
ok(actuel == attendu, "app/index.html correspond à src/BelRekot.html" if actuel == attendu else "app/index.html est PÉRIMÉ : lance  python3 build.py")
sw = open(os.path.join(ICI, "app", "sw.js"), encoding="utf-8").read(); v = re.search(r"belrekot-v\d+", sw)
ok(bool(v), f"service worker : cache {v.group(0) if v else 'INTROUVABLE'} (monte le numéro à chaque version distribuée)")
for f in ("cultures_ht.json", "belrekot_db_ht.json", "diksyonè_agwonomi_ht.json"):
    p = os.path.join(ICI, "data", f)
    try: json.load(open(p, encoding="utf-8")); ok(True, f"données actives : data/{f}")
    except Exception as e: ok(False, f"data/{f} illisible ou absent ({e})")
for f in ("server.py", "plant_disease.py"):
    try: py_compile.compile(os.path.join(ICI, "server", f), doraise=True); ok(True, f"server/{f} compile")
    except Exception as e: ok(False, f"server/{f} : {e}")
# Garde-fou linguistique : une seule graphie, « Latibonit » (pas Artibonit/Atibonit)
_txt = " ".join(open(os.path.join(ICI, "data", f), encoding="utf-8").read() for f in ("cultures_ht.json", "belrekot_db_ht.json", "varyasyon_lengwistik_ht.json")) + open(os.path.join(ICI, "src", "BelRekot.html"), encoding="utf-8").read()
ok(not re.search(r"Artibonit|Atibonit", _txt), "graphie unique « Latibonit » (aucun Artibonit/Atibonit)")
m = os.path.join(ICI, "server", "models", "maladi_tomat.onnx"); print(("ℹ️  modèle tomate présent" if os.path.exists(m) else "ℹ️  modèle tomate absent (normal : l'app marche sans)"))
sys.exit(1 if bad else 0)
