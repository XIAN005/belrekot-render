# CLAUDE.md — BèlRekòt, voix et déploiement (à lire avant de répondre)

## Le projet en une phrase
BèlRekòt est un assistant mobile **100 % kreyòl** pour agriculteurs haïtiens (Toma, une tomate, est la mascotte) : météo + conseil d'arrosage, 31 fiches de cultures, diagnostic par photo, conversation vocale, jounal jaden. Hackathon Ayiti AI 2026, thème **« l'IA au-delà des conditions idéales »**. Prototype : pas de test sur téléphone réel, kreyòl non relu par un natif, données 1990 non validées par un agronome, **aucun nom de pesticide ni dose**.

## Deux dépôts
- `https://github.com/ayitiai/2026-team-belrekot` — dépôt d'équipe ; le projet est dans `BelRekot-resous/`.
- `https://github.com/XIAN005/belrekot-render` — **copie à plat** du même projet (Dockerfile, `app/`, `server/`, `data/` à la racine) destinée à Render. Ne pas éditer l'un sans synchroniser l'autre.

## Architecture de la voix (question la plus fréquente)

**Fatiman n'est PAS dans l'image Render.** Le Dockerfile utilise une image CPU légère (`python:3.12-slim`), `BELREKOT_NO_TTS=1`, pas de `torch`. Render fournit l'app, l'API, les fiches, Gemini et le proxy. La voix naturelle vient du **serveur GPU Colab**.

```
Téléphone
   → Render  /api/tts  (proxy)
   → VOICE_SERVER_URL = https://xxxx.trycloudflare.com
   → Colab GPU  /api/tts  → Fatiman (texte kreyòl → audio)
   → audio renvoyé au téléphone
```
Le chemin est identique pour la dictée : `/api/stt` → `VOICE_SERVER_URL` → **Oswald** (voix → texte kreyòl) sur Colab. Le diagnostic tomate peut lui aussi être déporté avec `GPU_SERVER_URL` vers le même tunnel.

### Variables à connaître
| Variable | Où | Rôle |
|---|---|---|
| `GEMINI_API_KEY` | Render **et** Colab (secret) | cerveau de Toma + vision ; jamais dans la page |
| `VOICE_SERVER_URL` | Render | URL du tunnel Colab pour Fatiman/Oswald ; absente = voix du téléphone |
| `GPU_SERVER_URL` | Render | URL du tunnel Colab pour le modèle maladie (optionnel) |
| `BELREKOT_TRUST_PROXY=1` | image Render + notebook | derrière Cloudflare, la limite de débit compte la vraie IP |
| `BELREKOT_RATE=200` | notebook Colab | Render envoie tout depuis une seule IP |
| `GPU_SERVER_TIMEOUT` / `GPU_SERVER_COOLDOWN` | Render | 6 s / 60 s |
| `VOICE_TTS_TIMEOUT` / `VOICE_STT_TIMEOUT` / `VOICE_COOLDOWN` | Render | 40 s / 30 s / 30 s |

### Comportement précis
- `server/voice_proxy.py` sonde `/api/health` du GPU en arrière-plan (20 s) ; `/api/health` de Render n'attend jamais la sonde et renvoie `voice_ready` / `speech_ready` ORés avec l'état du proxy.
- Quand le GPU ne répond pas : pause de 30 s, `/api/tts` renvoie 503, **l'app rebascule automatiquement sur `speechSynthesis` (voix du navigateur/téléphone)**. Toma parle toujours, mais avec une voix synthétique, pas Fatiman.
- Côté téléphone, la voix Fatiman est utilisée seulement si : réglage **« Natirèl (Toma) »** (`VENG !== 'phone'`), **pas en mòd ekonomik**, voix non coupée, et `VOICE_SRV` vrai (d'après `/api/health`). Sinon : voix rapide du téléphone.
- L'URL `*.trycloudflare.com` **change à chaque redémarrage du tunnel** : il faut remettre `VOICE_SERVER_URL` et `GPU_SERVER_URL` dans Render à chaque fois. Colab gratuit coupe après ~90 min d'inactivité : laisser l'onglet ouvert.

## Lancer le serveur GPU (procédure courte)
1. Colab → ouvrir `server/BelRekot_test_colab.ipynb` → **Runtime : GPU T4**.
2. Secret 🔑 `GEMINI_API_KEY` (accès au notebook activé). Pas d'autre secret obligatoire.
3. Cellules **0 → 1 → 2 → 3 → 4 → 5 → 6** dans l'ordre.
   - `1` : uploader `BelRekot-resous-v122.zip` (le notebook gère les zip à plat).
   - `4` : serveur uvicorn ; vérifier `voice_ready` / `speech_ready` dans le JSON.
   - `6` : tunnel Cloudflare → URL + QR code. Laisser l'onglet ouvert.
4. Mettre cette URL dans les variables Render (`VOICE_SERVER_URL`, et `GPU_SERVER_URL` si le modèle tomate est présent).
5. Vérifier : `curl <URL>/api/health` → `ready`, `voice_ready`, `speech_ready`.

Le modèle maladie tomate est optionnel : il est entraîné par `server/BelRekot_maladi_tomat.ipynb` (PlantVillage + PlantDoc) puis copié dans `server/models/` avant le build Docker. Sans lui, `disease_ready: false` et l'app utilise Gemini Vision avec un message honnête.

## Vérifications à citer
- `python3 tools/check.py` → tout ✅ (index généré, SW, données, compilation, graphie « Latibonit »).
- `python3 -m pytest -q tests` → **32 tests passent**.
- `node tests/lint_ui.js` → 333 pages, 0 écart (nécessite Playwright).
- `node tests/smoke.js` → 331 pages (nécessite Playwright).

## Réponses courtes aux questions du jury
- « La voix vient d'où ? » — Fatiman tourne sur Colab GPU ; Render la relaie, avec repli sur la voix du téléphone si Colab est indisponible.
- « Et sans internet ? » — l'app s'ouvre, 31 fiches, jounal et météo en cache fonctionnent hors ligne ; démo en mode avion.
- « Le modèle maladie marche au champ ? » — non validé ; l'app affiche 3 hypothèses avec % et dit quand elle hésite.
- « Who validated the advice? » — fiches du Mémento de l'agronome / Agrodok, pas encore validées par un agronome haïtien ; c'est écrit dans l'app.
- « Pourquoi pas de pesticides ? » — choix volontaire : aucun nom ni dose, renvoi vers un agronome.
