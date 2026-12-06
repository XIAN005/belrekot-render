"""Tès estrikti ak rekonesans pou baz varyasyon lengwistik v75."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))

from variation import DATA, VARIATIONS, variation_matches, variation_prompt_rules  # noqa: E402
from tools_kreyol import lookup_knowledge, system_prompt  # noqa: E402


def test_all_ten_departments_are_present_once():
    names = [x["non"] for x in DATA["depatman"]]
    assert len(names) == 10
    assert len(set(names)) == 10


def test_research_sources_are_documented():
    ids = {x["id"] for x in DATA["sous"]}
    assert {"apics_hc", "govain_2022", "valdman_2015", "ldc_haitian_creole_lsp"}.issubset(ids)
    for item in VARIATIONS:
        assert item["sous"]
        assert set(item["sous"]).issubset(ids)


def test_northern_kin_a_variant_is_recognized():
    found = variation_matches("Liv sa se kin a w")
    assert any(x["id"] == "nord_possesif_kin_a" for x in found)


def test_southern_pe_variant_is_recognized():
    found = variation_matches("Mwen pe travay nan jaden an")
    assert any(x["id"] == "sid_aspe_pe" for x in found)


def test_southern_plural_variant_is_recognized():
    found = variation_matches("Ti neg la yo")
    assert any(x["id"] == "sid_pliryel_la_yo" for x in found)


def test_northern_ake_variant_is_recognized():
    found = variation_matches("Vini ake m")
    assert any(x["id"] == "nord_ake" for x in found)


def test_variation_is_added_to_knowledge_lookup():
    result = lookup_knowledge("Mwen pe travay", [])
    assert "[Varyasyon lengwistik: sid_aspe_pe]" in result


def test_toma_prompt_has_non_stigmatizing_policy():
    prompt = system_prompt([], [])
    assert variation_prompt_rules() in prompt
    assert "san rele l fot" in prompt
    assert "pa pèmèt ou devine depatman" in prompt


def test_short_ambiguous_fragments_do_not_trigger_variation():
    assert variation_matches("Mwen renmen plant sa") == []


def test_department_mapping_does_not_claim_each_department_has_its_own_dialect():
    assert len(DATA["gwo_zon_rechèch"]) == 3
    assert "kad jeneral" in DATA["gwo_zon_rechèch"][0]["nòt"].lower()
    assert "zòn tranzisyon" in next(x for x in DATA["depatman"] if x["non"] == "Nip")["estati"]


def test_client_prompt_includes_cautious_examples():
    source = (ROOT / "src/BelRekot.html").read_text(encoding="utf-8")
    assert "kin a + pwonon ak ake" in source
    assert "pe + vèb" in source
    assert "pa règ pou tout moun oswa tout depatman" in source
