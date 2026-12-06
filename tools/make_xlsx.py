#!/usr/bin/env python3
"""Régénère data/Base_cultures_Haiti_BelRekot_ht.xlsx depuis les JSON actifs (source de vérité).
    python3 tools/make_xlsx.py          # puis python3 tools/make_xlsx.py --verify
6 feuilles (même structure que l'ancienne v5) ; une cellule = une valeur du JSON, sans résumé."""
import csv, io, json, os, sys
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
ICI = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D = os.path.join(ICI, "data")
OUT = os.path.join(D, "Base_cultures_Haiti_BelRekot_ht.xlsx")
cj = json.load(open(os.path.join(D, "cultures_ht.json"), encoding="utf-8")); db = json.load(open(os.path.join(D, "belrekot_db_ht.json"), encoding="utf-8"))
head = next(csv.reader(io.StringIO(open(os.path.join(D, "cultures_ht.csv"), encoding="utf-8-sig", newline="").read())))
S = lambda v: v if isinstance(v, str) else ("" if v is None else v if isinstance(v, (int, float)) else json.dumps(v, ensure_ascii=False))
def sheets():
    yield "Kilti_Detaye", head, [[S(x[k]) for k in cj[0].keys()] for x in cj]
    P = ["id", "kategori_ht", "pati_plant_lan", "sentom_ht", "tes_teren_ht", "aksyon_ak_prevansyon_ht", "source_agrodok"]
    yield "Dyagnostik_Teren", P, [[S(x.get(k)) for k in P] for x in db["dyagnostik_pwoblem"]]
    R = ["id", "ht", "saisons_ht", "pluie_an_mm", "note_ht", "cyclones_ht", "p"]
    rows = [[S(x.get(k)) for k in R] for x in db["regions"]] + [["", "", "", "", "", "", ""]] + [["Règ klima"] + [""] * 6] + [[S(x["id"]), S(x["texte_ht"]), "", "", "", "", S(x.get("p"))] for x in db["climat_regles"]]
    yield "Rejyon_Klima", R, rows
    C = ["id", "ht", "fr", "besoin_eau_mm_cycle", "source_eau", "maladies", "statut_maladies_ht"]
    rows = [[S(x.get(k)) for k in C] for x in db["cultures"]] + [["", "", "", "", "", "", ""]] + [["Dlo ak tè"] + [""] * 6] + [[S(x["id"]), S(x["texte_ht"]), "", "", "", "", S(x.get("p"))] for x in db["eau_sol"]]
    yield "Bezwen_Dlo_Rezime", C, rows
    for nom, cle in (("Pwoteksyon_San_Chimik", "pratik_pwoteksyon_san_pwodui_chimik"), ("Fetilite_Te", "jesyon_fetilite_te")):
        K = ["id", "kategori", "tit_ht", "objektif_ht", "metod_teren_ht" if cle.startswith("pratik") else "metod_ak_chif_ht", "limit_ak_prekosyon_ht", "source_agrodok"]
        yield nom, K, [[S(x.get(k)) for k in K] for x in db[cle]]
def build():
    wb = Workbook(); wb.remove(wb.active)
    for nom, h, rows in sheets():
        ws = wb.create_sheet(nom); ws.append(h)
        for r in rows: ws.append(r)
        for c in ws[1]: c.font = Font(bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor="2F7D4F"); c.alignment = Alignment(wrap_text=True, vertical="top")
        for row in ws.iter_rows(min_row=2):
            for c in row: c.alignment = Alignment(wrap_text=True, vertical="top")
        for i in range(1, ws.max_column + 1): ws.column_dimensions[ws.cell(1, i).column_letter].width = 34 if i > 1 else 24
        ws.freeze_panes = "B2"
    wb.save(OUT)
def verify():
    wb = load_workbook(OUT); bad = 0
    for nom, h, rows in sheets():
        ws = wb[nom]; got = [[("" if c.value is None else c.value) for c in r] for r in ws.iter_rows(values_only=False)]
        want = [list(h)] + rows
        if got != want: bad += 1; print("❌", nom)
        else: print("✅", nom, len(rows), "lignes")
    txt = " ".join(str(c.value) for ws in wb for r in ws.iter_rows() for c in r if c.value)
    for mot in ("ravageurs", "Berejen", "Artibonit", "Atibonit"):
        if mot in txt: bad += 1; print("❌ mot interdit :", mot)
    print("6 feuilles" if len(wb.sheetnames) == 6 else "❌ feuilles", wb.sheetnames); return bad
if __name__ == "__main__":
    if "--verify" in sys.argv: sys.exit(1 if verify() else 0)
    build(); print("écrit", OUT)
