# BèlRekòt — Hackathon Ayiti AI 2026 (README du jury)

> **Qui l'utilise, en Haïti ?** Un·e agriculteur·rice (maraîcher, planteur de riz, de maïs, de haricot, de tomate…) qui a un téléphone Android, une connexion intermittente, et qui parle créole. Il/elle ne lit pas un manuel de 200 pages : il/elle veut savoir *quand arroser, si la pluie arrive, ce que cette feuille a*, dans sa langue, même sans réseau.

**Démo en ligne :** https://belrekot.onrender.com  ·  **Santé :** https://belrekot.onrender.com/api/health
**Statut (à tenir à jour) :** voir section 6.

## 1. Ce que fait BèlRekòt
Assistant mobile 100 % créole (mascotte **Toma**) : météo + conseil d'arrosage (pluie prévue contre eau perdue), fiches de **31 cultures** d'Haïti, diagnostic par photo, conversation vocale, journal de jardin. **Pas de nom de pesticide ni de dose** ; renvoi vers un agronome en cas de doute.

## 2. Résilience (thème de l'édition) — ce qui marche sans réseau / avec peu de réseau
- **Page + fiches en cache** (service worker) : l'app s'ouvre en mode avion ; les 31 fiches, le journal et le diagnostic de base fonctionnent hors ligne.
- **Mode économique** (2G / données limitées, automatique ou manuel) : délais d'attente adaptés, pas de préchauffage de la voix serveur, voix du téléphone au lieu de la voix serveur.
- **Météo** : trois modèles (Open-Meteo, médiane) ; si le réseau tombe, dernière prévision enregistrée sur le téléphone + saison/région.
- **Toma** : Gemini quand il y a du réseau ; sinon réponses tirées des fiches locales (moins riches, mais utiles).
- **Courant coupé** : tout reste sur le téléphone (journal, préférences) ; copie de secours exportable.
- **Serveur** : image légère CPU sans GPU ; si le serveur tombe, l'app reste utilisable seule.

## 3. Ce qui existait AVANT le vendredi 4 décembre (18 h) — à confirmer avec l'historique des commits
- Application complète (`src/BelRekot.html` → `app/index.html`), 5 onglets, hors ligne, thème clair/sombre, journal de jardin.
- 31 fiches de cultures (créole), base de données agronomique, dictionnaire agronomique, personnalité de Toma.
- Serveur FastAPI : chat Gemini, voix (Oswald ASR / Fatiman TTS), outils météo.
- Versions jusqu'à ~v95 : parcours micro/écoute, tests de fumée (331 pages).

## 4. Ce qui a été fait PENDANT le hackathon — à confirmer avec l'historique des commits
- **v96–v96c** : durcissement sécurité (limite de débit, CORS fermé, jeton admin, `TRUST_PROXY`), correction du bug Gemini 400 (`thinkingBudget`→`thinkingLevel` + reprise automatique).
- **v97** : modèle **maladie de la tomate par photo** (MobileNetV3, ONNX CPU) + route `/api/diagnose` + carte « Dezyèm opinyon » dans Dyagnostik.
- **v98–v99** : carte météo plus claire (min/max, ressenti, altitude, accord entre modèles, alerte forte chaleur) ; noms de lieux via GPS (~70 lieux, hors ligne).
- **v99b** : garde-fous (`tools/check.py` : index à jour, cache du service worker, données, compilation).
- **v100b–v101** : guide linguistique créole v1.1 + lint d'interface (333 pages, 0 écart), messages d'erreur simples, corrections de données, XLSX regénéré et vérifié.
- **v102–v112** : refonte visuelle cohérente (Tan, Plant, Jounal, Dyagnostik, Paramèt) : météo par heure + température, 31 icônes de plantes dessinées pour l'app (SVG), journal de jardin guidé, diagnostic (choix galerie corrigé, bouton nouveau diagnostic), hub Paramèt avec réglages rapides, tutoriels guidés refaits (étapes ciblées, navigation par glissement).
- **v113–v115** : sous-pages Paramèt, gid (tuto) amélioré, notebook tomate avec PlantDoc + test terrain, serveur GPU déporté optionnel (`GPU_SERVER_URL`, repli Gemini), photos réduites à 512 px, `.gitignore` complété.
- **Plan B léger** : `Dockerfile` + serveur sans `torch` (Gemini + fiches) ; `docs/DEPLOIEMENT.md`.

## 5. Outils, modèles, API, bibliothèques et jeux de données utilisés (déclaration)
| Quoi | Rôle | Licence / source |
|---|---|---|
| **Gemini** (Google AI Studio, ex. `gemini-3.5-flash-lite`) | cerveau de Toma (texte), via le serveur | conditions Google ; clé côté serveur uniquement |
| **Oswald** (ASR créole) | reconnaissance vocale serveur (option GPU) | Apache-2.0 |
| **Fatiman** (TTS créole) | voix de Toma (option GPU) | CC-BY-4.0, crédit jsbeaudry |
| **Makandal** (LLM local, optionnel) | alternative à Gemini, désactivée par défaut | conditions Gemma (accès restreint) |
| **Open-Meteo** | météo (ECMWF/GFS/ICON), CC-BY-4.0 | https://open-meteo.com |
| **PlantVillage** (feuilles de tomate) | entraînement du modèle maladie tomate | Hughes & Salathé, 2015 — CC BY-SA 3.0 d'après le dépôt spMohanty (README_HF.md), **à confirmer avant la finale** |
| **PlantDoc** (photos de tomate en conditions réelles) | entraînement + test terrain du modèle tomate | CC BY 4.0 (Singh et al., 2020) |
| **MobileNetV3 / PyTorch → ONNX Runtime** | modèle maladie tomate, inférence CPU | licences BSD/MIT |
| **FastAPI, Uvicorn, NumPy, Pillow** | serveur | MIT / BSD |
| **Service worker, Web Speech API** | hors ligne, dictée du navigateur | standards web |
| **Poppins** | police incrustée | SIL OFL 1.1 |
| **Mémento de l'agronome (GRET/FAMV 1990), Agrodok 2/28/30 (Agromisa/CTA)** | source des fiches ; reformulées en créole par l'équipe | manuels publics, **non validés par un agronome** |
| **Playwright, pytest** | tests | Apache-2.0 / MIT |

Assistance IA : le code et les textes ont été écrits avec l'aide d'un assistant IA (Claude, Anthropic) et relus par l'équipe.

## 6. Statut honnête (à mettre à jour à chaque point d'étape)
**Marche :** app hors ligne, fiches, météo, Toma (Gemini), tests automatiques (pytest 32/32, smoke 331 pages, lint 333 pages 0 écart, `tools/check.py` OK) ; **parcours complet testé sur plusieurs téléphones et une tablette** (voix, photo, GPS, mode avion).
**Pas encore validé :**
- créole non relu par un locuteur natif ; fiches non validées par un agronome ;
- modèle tomate : ~99 % sur PlantVillage (photos de labo), **non testé sur des photos de champ** — la carte affiche un message prudent quand il hésite ;
- météo par heure testée avec données simulées seulement (API Open-Meteo non joignable depuis notre environnement de test) ;
- coordonnées de ~70 lieux saisies de mémoire, à relire.

## 7. Au-delà d'Haïti
Même problème pour les petits agriculteurs créolophones et francophones des Caraïbes, d'Afrique de l'Ouest et ailleurs : peu de réseau, langue peu servie par l'IA, conseils agricoles inaccessibles. Les fiches, la voix et la météo se remplacent par langue/région.

## 8. Lancer
Voir `README.md` (essai en 2 minutes) et `docs/DEPLOIEMENT.md` (en ligne). Tests : `python3 -m pytest tests && python3 tools/check.py`.
