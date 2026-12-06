# Source de vérité — à lire avant de toucher quoi que ce soit

## 1. Le code de l'application
- **On édite SEULEMENT `src/BelRekot.html`.**
- `app/index.html` est **généré** (jamais édité à la main). Après chaque modification : `python3 build.py`.
- Contrôle : `python3 tools/check.py` dit ❌ si `app/index.html` est périmé.

## 2. Les données
- **Actives (lues par le serveur) :** `data/cultures_ht.json`, `data/belrekot_db_ht.json`, `data/diksyonè_agwonomi_ht.json` (+ `cultures_ht.csv`, `Base_cultures_Haiti_BelRekot_ht.xlsx` = mêmes données, pour relecture).
- **Archives, ne pas brancher :** `data/source-fr/` (version française d'origine) et `data/source-v5/` (ancienne version créole).
- Toute correction de contenu se fait dans les fichiers actifs, puis on relance les tests (`pytest tests`).

## 3. Service worker pendant le développement
- Le cache peut montrer une ancienne version. Tester en **navigation privée**, ou Chrome > DevTools > Application > Service Workers > « Update on reload » + « Clear site data ».
- À chaque version distribuée : changer `belrekot-vNN` dans `app/sw.js`.
- Sur le téléphone : fermer l'app, rouvrir ; si elle est installée, effacer les données du site.

## 4. Dépendances externes et plan B pour la démo
| Ce qui peut tomber | Ce qui continue de marcher |
|---|---|
| Gemini (quota, clé, latence) | Conseils météo/arrosage locaux, fiches des 31 plantes, Jounal, réponses de secours tirées des fiches |
| Serveur Colab / tunnel | Micro du navigateur + voix du téléphone, météo directe depuis le téléphone |
| Modèle de maladies absent | Diagnostic par Gemini seul |
| Internet coupé | Fiches, Jounal, météo en cache (« Dènye done »), conseils hors ligne |

**Avant le pitch (15 min) :** `python3 tools/check.py` · Colab : cellules 0→6, puis 7 si doute · rejouer 3 questions + 1 photo + le micro sur le téléphone de démo (déjà validé sur plusieurs appareils) · avoir une **vidéo de démo** prête · garder le zip de la dernière version qui marche.

## 5. Lint linguistique de l'interface (étape 5, gid v1.1)
- `node tests/lint_ui.js` (serveur `app/` sur le port 8766) lit le texte visible + `aria-label`/`title`/`placeholder` de toutes les pages et signale : termes à éviter (offline, backup, restore…), graphies (wouze/awozaj, Dyagnostik, Paramèt), unités collées au chiffre (`25 °C`), fuites techniques, espace avant virgule/point.
- Messages d'erreur : simples pour l'utilisateur. Détails techniques (code HTTP, « tinèl la kanpe ») seulement avec `?dbg=1` ajouté à l'adresse (`?dbg=0` pour couper).
