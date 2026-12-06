#!/usr/bin/env bash
# Vérifie, commit, pousse et pose le tag final-demo. À lancer AVANT 16 h dimanche.
set -e
cd "$(dirname "$0")/.."
python3 build.py >/dev/null
python3 tools/check.py
python3 -m pytest -q tests
if git grep -nE "AIza[0-9A-Za-z_-]{20,}|hf_[0-9A-Za-z]{20,}|sk-[0-9A-Za-z]{20,}" -- . ':!*.ipynb' ':!tests' ; then
  echo "❌ clé/jeton trouvé dans le dépôt : retire-le avant de pousser"; exit 1; fi
git add -A
git commit -m "Version finale pour le jury" || echo "(rien de nouveau à committer)"
git push
git tag -f final-demo
git push -f origin final-demo
echo "✅ Tag final-demo poussé. Vérifie-le sur GitHub : onglet Tags / Releases."
git ls-remote --tags origin final-demo
