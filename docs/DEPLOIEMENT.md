# Mettre BèlRekòt en ligne (lien stable pour le jury)

Le guide du hackathon dit : *« Mettez votre projet en ligne dès samedi. Le déploiement prend toujours plus de temps que prévu. »*
Un tunnel Colab change d'adresse et s'éteint : bon pour tester, **mauvais comme lien officiel**.

## Plan A (recommandé) — image légère sur un hébergeur gratuit (Render, Railway, Fly.io, Hugging Face Space « Docker »)
Le `Dockerfile` à la racine sert **l'app et l'API sur la même adresse HTTPS** (donc micro et GPS OK).

**Render (exemple)**
1. Pousse le dépôt sur GitHub (privé, org Ayiti AI) ; sur render.com → *New → Web Service* → choisis le dépôt, *Runtime : Docker*.
2. *Environment* : ajoute `GEMINI_API_KEY` (la clé reste là, jamais dans le code ni dans la page). Optionnel : `GEMINI_MODEL`.
3. Déploie ; ouvre l'URL `https://….onrender.com` ; vérifie `https://…/api/health` → `"ready": true`.
4. Plan gratuit : le service s'endort après ~15 min. **Avant la démo, ouvre l'URL 2 minutes plus tôt** pour le réveiller.

**Hugging Face Space (Docker)** : crée un Space *Docker*, pousse le dépôt, ajoute `GEMINI_API_KEY` dans *Settings → Secrets*, et mets `app_port: 8000` dans l'en-tête du README du Space.

## Ce que fait / ne fait pas l'image légère
| Fonction | Image légère | Colab GPU (plan complet) |
|---|---|---|
| App, fiches, météo, hors ligne | ✅ | ✅ |
| Toma (texte) via Gemini | ✅ | ✅ |
| Voix de Toma (Fatiman) | ❌ (voix du téléphone) | ✅ |
| Dictée créole serveur (Oswald) | ❌ (dictée du navigateur) | ✅ |
| Diagnostic tomate par photo | ✅ si `server/models/maladi_tomat.onnx` est dans l'image | ✅ |

Le serveur démarre sans `torch` (mode léger) ; `/api/health` montre `voice_ready`/`speech_ready` = false, et l'app se replie toute seule.

## Modèle tomate dans l'image
Copie `maladi_tomat.onnx` et son JSON dans `server/models/` **avant** le build (le dossier est copié avec `server/`). Si tu ne le mets pas, `disease_ready` reste false et tout le reste marche.

## Plan B (si l'hébergeur tombe) — démo locale
`cd server && GEMINI_API_KEY=… uvicorn server:app --port 8000` puis ouvrir `http://localhost:8000` (le micro marche sur localhost), ou la **vidéo enregistrée** (voir `docs/DEMO-3MIN.md`).

## À vérifier une fois en ligne (5 min)
- [ ] `/api/health` → `ready: true`
- [ ] Onglet Tan : météo + nom du lieu
- [ ] Pale : une question → réponse de Toma
- [ ] Mode avion : l'app se recharge et les fiches s'ouvrent
- [x] Sur plusieurs téléphones et une tablette : parcours complet validé (voix, photo, GPS, hors ligne)

## Variante hybride : Render/HF (CPU) + Colab (GPU) pour la démo
Sur l'hébergeur léger, ajoute les variables d'environnement vers le tunnel Colab (ex. `https://xxxx.trycloudflare.com`, sans `/` final) :
- **`VOICE_SERVER_URL`** : Render proxifie alors `/api/tts` (Fatiman) et `/api/stt` (Oswald) vers le GPU Colab. `/api/health` annonce `voice_ready` / `speech_ready` d'après une sonde en arrière-plan (20 s, jamais bloquante, amorcée dès le démarrage du conteneur). Si Colab est éteint, injoignable ou en erreur : pause de `VOICE_COOLDOWN` s (30 s), `/api/tts` renvoie `503` et l'app bascule automatiquement sur la voix (`speechSynthesis`) et la dictée du téléphone, sans message d'erreur.
- **`GPU_SERVER_URL`** (optionnel) : Render demande d'abord `/api/diagnose` au GPU Colab (délai `GPU_SERVER_TIMEOUT`, 6 s) ; s'il ne répond pas, il se met en pause `GPU_SERVER_COOLDOWN` s (60 s), puis utilise le modèle ONNX local s'il existe, sinon **Gemini Vision seul**, sans erreur.

**Important :** l'adresse `*.trycloudflare.com` change à chaque redémarrage du tunnel Colab. Lorsqu'on met à jour `VOICE_SERVER_URL` ou `GPU_SERVER_URL` dans Render, **Render redéploie automatiquement le conteneur (~1 à 2 min)**. (Le QR code affiché par la cellule 6 de Colab pointe directement vers le tunnel Colab ; en mode hybride, donne l'URL Render aux utilisateurs).
Réglages : `VOICE_TTS_TIMEOUT` (40 s), `VOICE_STT_TIMEOUT` (30 s), `VOICE_COOLDOWN` (30 s), `GPU_SERVER_TIMEOUT` (6 s), `GPU_SERVER_COOLDOWN` (60 s).
