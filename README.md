# BèlRekòt — déploiement Render 🍅

Copie **à plat** du projet BèlRekòt (le contenu de `BelRekot-resous/` est ici à la racine) destinée à un déploiement **Docker** sur Render. L'équipe et le code source complet sont dans `https://github.com/ayitiai/2026-team-belrekot`.

Assistant mobile 100 % kreyòl pour agriculteurs haïtiens : météo + conseil d'arrosage, 31 fiches de cultures, diagnostic par photo, conversation vocale, jounal jaden. Hackathon Ayiti AI 2026 — *l'IA au-delà des conditions idéales*.

> **Démo en ligne :** https://belrekot.onrender.com · **Santé :** `https://belrekot.onrender.com/api/health`

---

## 1. Déployer sur Render

1. https://dashboard.render.com → **New → Web Service** → dépôt **`XIAN005/belrekot-render`**, **Runtime : Docker**.
2. **Environment** :

| Variable | Valeur | Rôle |
|---|---|---|
| `GEMINI_API_KEY` | clé Google AI Studio | cerveau de Toma + vision ; **obligatoire** |
| `VOICE_SERVER_URL` | URL du tunnel Colab (cellule 6) | voix Fatiman + dictée Oswald |
| `GPU_SERVER_URL` | la même URL | diagnostic tomate déporté (optionnel) |
| `GEMINI_MODEL` | vide = choix auto | modèle Gemini |

3. Déploie. Le Dockerfile sert l'app **et** l'API sur le même port (`8000`, ou `${PORT}` fourni par Render) → micro et GPS autorisés en HTTPS.
4. Vérifie : `curl https://TON-SERVICE.onrender.com/api/health` → `"ready": true`.
5. Plan gratuit : le service s'endort après ~15 min → ouvre l'URL 2 min avant la démo.

`BELREKOT_TRUST_PROXY=1` et `BELREKOT_NO_TTS=1` sont déjà dans l'image ; rien à ajouter.

⚠️ **Modifier une variable redéploie le conteneur** (1–3 min). Ne touche plus rien pendant la démo.

---

## 2. Activer Colab (voix et GPU)

1. Ouvre [`server/BelRekot_test_colab.ipynb`](server/BelRekot_test_colab.ipynb) dans https://colab.research.google.com → **Runtime : GPU T4**.
2. Secret 🔑 `GEMINI_API_KEY` (accès au notebook activé).
3. Cellules **0 → 1 → 2 → 3 → 4 → 5 → 6** :
   - `1` : uploade `BelRekot-resous-v122-final.zip` (archive à plat, noms UTF-8 corrects) ;
   - `4` : `voice_ready: true`, `speech_ready: true` ;
   - `5` : 5 ✅ ;
   - `6` : URL `https://xxxx.trycloudflare.com` + QR code. **Laisse l'onglet ouvert.**
4. Mets cette URL dans `VOICE_SERVER_URL` (et `GPU_SERVER_URL`) sur Render.

**Fatiman n'est pas dans l'image Render** : il tourne sur Colab et Render relaie l'audio. L'URL du tunnel **change à chaque redémarrage de Colab** → il faut remettre les variables (redéploiement automatique).

---

## 3. Tester

```bash
curl https://TON-SERVICE.onrender.com/api/health
curl -X POST https://TON-SERVICE.onrender.com/api/tts \
  -H 'Content-Type: application/json' \
  -d '{"text":"Bonjou! Mwen se Toma."}' -o /tmp/tts.mp3
```

Sur le téléphone (Chrome) : ouvre l'URL, autorise micro + GPS, Paramèt → **Natirèl (Toma)** (pas mode économique), question vocale dans **Pale**, photo dans **Dyagnostik**, puis **mode avion** et recharge.

Ajoute `?dbg=1` à l'URL pour voir les détails techniques pendant les tests.

---

## 4. Repli automatique

| Panne | Ce qui continue de marcher |
|---|---|
| Colab éteint / URL périmée | App, fiches, Gemini texte, voix du navigateur (proxy : pause 30 s) |
| Render indisponible | App locale seule (`python3 -m http.server` dans `app/`) |
| Internet coupé | Page en cache, 31 fiches, jounal, dernière météo |
| Modèle tomate absent | Gemini Vision + message honnête (`disease_ready: false`) |

---

## 5. Vérifications et documents

```bash
python3 tools/check.py              # tout ✅
python3 -m pytest -q tests          # 32 passed
node tests/lint_ui.js               # 333 pages, 0 écart (Playwright)
```

- [Déploiement détaillé](docs/DEPLOIEMENT.md)
- [Déclaration pour le jury](docs/HACKATHON-AYITI-AI-2026.md)
- [Démo en 3 minutes](docs/DEMO-3MIN.md) · [Checklist de rendu](docs/CHECKLIST-RENDU.md)
- [Source de vérité](docs/SOURCE-DE-VERITE.md) · [Historique des versions](docs/CHANGES.md)

Licences et crédits : [`NOTICE.txt`](NOTICE.txt). Prototype : données non validées par un agronome, aucun pesticide.
