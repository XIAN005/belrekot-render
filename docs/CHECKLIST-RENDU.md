# Checklist de rendu — Hackathon Ayiti AI 2026

⏰ **Dimanche 6 décembre, 16 h : plus rien n'est évalué.** Vise 14 h 30. Vérifie le tag sur GitHub.

## Déjà passé (à confirmer)
- [ ] **Jeudi 3 déc., 23 h 59** : vidéo de pitch (2 min) + lien public via le formulaire Tally. *Si ce n'est pas fait : écris vite à alo@ayiti.ai.*

## Vendredi soir
- [ ] Accès GitHub de chaque membre, groupe WhatsApp, lien Zoom
- [ ] Points d'étape 21 h et minuit (ou statut d'une ligne dans les Discussions GitHub)

## Samedi
- [ ] **Mise en ligne** (`docs/DEPLOIEMENT.md`) : URL stable testée sur téléphone en 4G
- [ ] Modèle tomate dans `server/models/` si tu veux le diagnostic en ligne
- [ ] Vérifier le mail/WhatsApp samedi soir : *équipe qui présente en direct ?*
- [ ] Enregistrer la **vidéo de secours** du parcours (`docs/DEMO-3MIN.md`)
- [ ] Dormir

## Dimanche avant 16 h — dans le dépôt GitHub
- [ ] Code final poussé
- [ ] README complété : copie/colle `docs/HACKATHON-AYITI-AI-2026.md` en tête du README du dépôt (ou lien), **avec** :
  - [ ] lien démo en ligne
  - [ ] ce qui existait **avant le 4 déc** (section 3) — ajuste avec `git log`
  - [ ] liste des outils/modèles/API/jeux de données (section 5) — **confirme la licence PlantVillage**
  - [ ] section Statut à jour
- [ ] Aucune clé / jeton dans le dépôt : `git grep -n "AIza\|hf_\|sk-"` ne doit rien afficher
- [ ] `python3 -m pytest tests && python3 tools/check.py` → tout vert
- [ ] Tag : `bash tools/tag_final.sh` (ou à la main ci-dessous), puis **vérifier que `final-demo` apparaît sur GitHub**

```bash
git add -A
git commit -m "Version finale pour le jury"
git push
git tag final-demo
git push origin final-demo
```
(si tu dois déplacer le tag : `git tag -f final-demo && git push -f origin final-demo`, mais seulement avant 16 h)
