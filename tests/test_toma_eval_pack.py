"""Tès estrikti pou seri 50 kesyon Toma a; pa rele okenn modèl IA."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACK = ROOT / "tests" / "toma_50_kreyol_eval.json"

def test_pack_has_50_cases():
    data = json.loads(PACK.read_text(encoding="utf-8"))
    assert len(data["cases"]) == 50
    assert [c["id"] for c in data["cases"]] == [f"TOMA-{i:02d}" for i in range(1, 51)]

def test_every_case_has_prompt_source_and_criteria():
    data = json.loads(PACK.read_text(encoding="utf-8"))
    for case in data["cases"]:
        assert case["prompt"].strip()
        assert case["source_basis"].strip()
        assert case["pass_criteria"].strip()
        assert case["status"] == "not_run_live"

def test_eval_pack_says_not_live_tested():
    data = json.loads(PACK.read_text(encoding="utf-8"))
    assert "pa reprezante rezilta yon tès modèl IA an dirèk" in data["note"]
