import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_glossary_has_unique_terms_and_required_fields():
    data = json.loads((ROOT / 'data/diksyonè_agwonomi_ht.json').read_text(encoding='utf-8'))
    terms = data['tèm']
    assert len(terms) >= 50
    names = [item['tèm'] for item in terms]
    assert len(names) == len(set(names))
    required = {'tèm', 'fòm_rekòmande', 'definisyon_senp', 'evite_oswa_prese', 'egzanp_itilizasyon', 'sous_nan_pwojè', 'estati'}
    assert all(required.issubset(item) for item in terms)


def test_glossary_sources_are_existing_project_files():
    data = json.loads((ROOT / 'data/diksyonè_agwonomi_ht.json').read_text(encoding='utf-8'))
    for item in data['tèm']:
        for source in item['sous_nan_pwojè']:
            assert (ROOT / source).is_file()


def test_targeted_language_fixes_are_present():
    data = json.loads((ROOT / 'data/belrekot_db_ht.json').read_text(encoding='utf-8'))
    diagnostic = {item['id']: item for item in data['dyagnostik_pwoblem']}
    assert 'Fèy yo woule anndan' in diagnostic['ensek_sise_sev']['sentom_ht']
    assert 'Mank eleman nitritif' in diagnostic['karans_fey_granmoun']['kategori_ht']
    assert 'Mank eleman nitritif' in diagnostic['karans_jen_fey']['kategori_ht']
