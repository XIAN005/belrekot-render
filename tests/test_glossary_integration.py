"""Tès entegrasyon diksyonè a nan zouti konesans ak enstriksyon Toma."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "server"))

from glossary import GLOSSARY, glossary_matches, glossary_prompt_rules  # noqa: E402
from tools_kreyol import lookup_knowledge, system_prompt  # noqa: E402


def test_glossary_loads_all_terms():
    assert len(GLOSSARY) == 59


def test_glossary_match_uses_accent_insensitive_exact_terms():
    found = {item["tèm"] for item in glossary_matches("Ki diferans ant rekòt ak randman?")}
    assert "rekòt" in found
    assert "randman" in found


def test_lookup_knowledge_returns_dictionary_entries_even_without_crop_hits():
    result = lookup_knowledge("Ki diferans ant fimye ak konpòs?", [])
    assert "[Diksyonè: fimye]" in result or "[Diksyonè: konpòs]" in result
    assert "Fòm rekòmande:" in result
    assert "Definisyon:" in result


def test_toma_system_prompt_includes_glossary_policy():
    prompt = system_prompt([], [])
    assert glossary_prompt_rules() in prompt
    assert "Diksyonè" in prompt


def test_glossary_does_not_claim_to_be_agronomic_evidence():
    rule = glossary_prompt_rules().lower()
    assert "li pa prèv pou yon dyagnostik oswa tretman" in rule
