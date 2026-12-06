# BèlRekòt 🍅

> 🌐 **Démo en ligne : _À COMPLÉTER dès que le déploiement est actif_** (ex. `https://…hf.space` ou `https://…onrender.com`) · santé du serveur : `<URL>/api/health`

**Kreyòl, an kout :** BèlRekòt se yon asistan telefòn pou kiltivatè ayisyen. Li di tan an, li konseye pou arose, li gen fich pou 31 plant, li gade foto fèy malad, epi l pale kreyòl ak ou. Toma, yon ti tomat, se maskòt la.

**En français :** assistant mobile pour agriculteurs haïtiens, entièrement en créole : météo et conseil d'arrosage, fiches de 31 cultures, diagnostic par photo, conversation vocale. La mascotte s'appelle Toma.

> **État : prototype de hackathon.** Pas encore testé sur un vrai téléphone. Le créole n'a pas été relu par un locuteur natif. Les données agronomiques (manuel de 1990) n'ont pas été validées par un agronome. Ne pas utiliser pour décider d'un traitement sans l'avis d'un agronome.

> 🏁 **Hackathon Ayiti AI 2026 :** déclaration pour le jury (avant/pendant, outils, données, statut) → [`docs/HACKATHON-AYITI-AI-2026.md`](docs/HACKATHON-AYITI-AI-2026.md) · mise en ligne → [`docs/DEPLOIEMENT.md`](docs/DEPLOIEMENT.md) · démo → [`docs/DEMO-3MIN.md`](docs/DEMO-3MIN.md)


## Transparence (règles du hackathon Ayiti AI 2026)
Détail complet et à jour : [`docs/HACKATHON-AYITI-AI-2026.md`](docs/HACKATHON-AYITI-AI-2026.md).

**Avant le vendredi 4 décembre (18 h) :** application complète (`src/BelRekot.html` → `app/index.html`, 5 onglets, hors ligne, journal), 31 fiches de cultures en créole, serveur FastAPI (chat Gemini, voix Oswald/Fatiman, outils météo), tests de fumée (versions jusqu'à ~v95).

**Pendant le week-end :** sécurité du serveur (v96), modèle maladie tomate par photo + route `/api/diagnose` (v97), météo claire + noms de lieux (v98–99), garde-fous `tools/check.py`, refonte visuelle (Tan, Plant, Jounal, Dyagnostik, Paramèt, tutoriels : v102–v113), notebook tomate avec photos de terrain PlantDoc (v114), serveur GPU déporté optionnel `GPU_SERVER_URL` avec repli Gemini + photos réduites à 512 px (v115), image Docker légère. L'historique des commits fait foi.

**Outils, modèles et données (licences) :**
| Quoi | Licence |
|---|---|
| Gemini (Google AI Studio), cerveau de Toma + vision | conditions Google ; clé côté serveur |
| Oswald (ASR), Fatiman (TTS), Makandal (optionnel) | Apache-2.0 · CC-BY-4.0 (jsbeaudry) · conditions Gemma |
| Open-Meteo (météo) | CC BY 4.0 |
| MobileNetV3 (torchvision), PyTorch, ONNX Runtime | BSD / MIT |
| PlantVillage (entraînement tomate, Hughes & Salathé 2015) | CC BY-SA 3.0 d'après le dépôt spMohanty — **à confirmer** |
| PlantDoc (photos de terrain, Singh et al. 2020) | CC BY 4.0 |
| FastAPI, Uvicorn, NumPy, Pillow, python-multipart | MIT / BSD |
| Poppins (police) | SIL OFL 1.1 |
| Mémento de l'agronome (GRET/FAMV 1990), Agrodok 2/28/30 | manuels publics, **non validés par un agronome** |
| Playwright, pytest | Apache-2.0 / MIT |

Assistance IA : code et textes écrits avec l'aide de Claude (Anthropic), relus par l'équipe.

---

## 1. Essayer en 2 minutes

L'app marche seule, sans serveur :

```bash
cd app
python3 -m http.server 8766      # puis ouvrir http://localhost:8766 dans Chrome
```

Sans serveur, Toma répond avec l'IA de la page ou, hors ligne, avec les fiches. Pour la voix créole, Gemini et le diagnostic par photo, il faut le serveur (partie 3).

## 2. Contenu du dossier

```
app/        L'application finale (index.html + service worker + icônes). À héberger telle quelle.
src/        Le code source commenté de l'app : un seul fichier, BelRekot.html. C'est lui qu'on modifie.
build.py    Fabrique app/index.html depuis src/ :  python3 build.py
server/     Serveur optionnel (FastAPI) : voix créole, Gemini, photo
tests/      Test de fumée : visite les 300+ pages et cherche les erreurs
data/       Données des cultures (créole v5 nettoyé pour le serveur ; source-v5/ = fichiers bruts reçus, avec noms de produits, à ne pas afficher ; source-fr/ = français d'origine)
design/     Palette, typographie, icônes SVG, mascotte
docs/       Personnalité de Toma
NOTICE.txt  Crédits et licences
```

**Modifier l'app :** éditer `src/BelRekot.html`, lancer `python3 build.py`, recharger. Le code est organisé en 14 sections numérotées (données, outils, icônes, thème, réseau, voix, IA, météo, état, pages, plantes, conversation, photo, routeur) ; la liste est en tête du fichier et chaque fonction importante a un commentaire `/** … */`.

## 3. Lancer le serveur (voix, Gemini, photo)

```bash
sudo apt install ffmpeg
pip install -r server/requirements.txt
export GEMINI_API_KEY=...                 # la clé reste sur le serveur, jamais dans la page
cd server && uvicorn server:app --host 0.0.0.0 --port 8000
python voice_test.py                      # vérifie la chaîne complète
```

- **Sur Colab (GPU T4)** : ouvrir `server/BelRekot_test_colab.ipynb` et suivre les cellules. Secrets Colab : `GEMINI_API_KEY` (et `HF_TOKEN` seulement pour Makandal).
- Le serveur sert aussi l'app sur `/`. Le micro et le GPS exigent **HTTPS** (sauf sur `localhost`).
- Le serveur enchaîne plusieurs modèles Gemini si l'un est lent ou en panne. Pour savoir lequel marche avec ta clé : `python gemini_check.py`.

| Variable | Rôle | Défaut |
|---|---|---|
| `GEMINI_API_KEY` | clé Google AI Studio | (obligatoire pour Gemini) |
| `GEMINI_MODEL` | modèle principal | `gemini-3.5-flash-lite` |
| `BELREKOT_LLM` | `gemini` ou `makandal` (modèle local) | `gemini` si la clé existe |
| `BELREKOT_RATE` | requêtes par minute et par IP (0 = illimité) | 40 |
| `BELREKOT_TTS_FMT` | `mp3` (léger) ou `wav` | `mp3` |
| `OPEN_METEO_URL`, `OPEN_METEO_KEY` | API météo de l'outil `weather` | Open-Meteo gratuit |

Autres variables (voix, délai, modèles de secours, Claude pour les photos) : voir l'en-tête de `server/server.py`.

## 4. Ce que fait l'app

| Onglet | À quoi ça sert |
|---|---|
| **Tan** | Météo du jour et des 5 jours ; alertes de vent et de pluie ; conseil d'arrosage (pluie prévue contre eau perdue par les plantes) ; saison et risque de cyclone de la région. Trois modèles météo ; Toma dit s'ils sont d'accord sur la pluie. |
| **Plant** | Jounal jaden (ce que je plante, fais, observe ; les 8 dernières notes aident Toma). Fiches de 31 cultures. Seize sont les plus complètes (dix d'entre elles en phrases courtes) ; les autres sont marquées « Ap verifye ». Chaque fiche affiche aussi le rendement attendu et le lien avec Haïti. Aucun nom de pesticide ni dose. |
| **Dyagnostik** | Photo de la feuille et symptômes → suggestion de problème, quoi faire, comment éviter. Marche sans réseau avec un diagnostic de base. |
| **Pale** | Discussion avec Toma, au clavier ou à la voix, avec historique. |
| **Paramèt** | Région ou GPS, voix, apparence (clair/sombre), mode économique, source météo, copie de secours, à propos. |

Autres points : guides pas à pas sur chaque page (bouton « ? »), marche hors ligne et sur connexion faible (page en cache, délais d'attente, mode économique en 2G), thème clair et sombre, animations qui respectent « réduire les animations ».

## 5. Vérifier que tout marche

```bash
cd app && python3 -m http.server 8766 &
NODE_PATH=$(npm root -g) node ../tests/smoke.js      # attend « 0 problème(s) »
```

## 6. Limites et confidentialité

- **Données envoyées :** les questions et les photos posées à Toma partent vers Google Gemini. L'app le dit dans Paramèt > A pwopo. Ne pas envoyer de photos de visages.
- **GPS :** l'app essaie d'abord une position rapide, puis une position précise si le délai passe ; elle affiche la ville la plus proche, la distance et la précision, signale une position hors d'Haïti, et se met à jour discrètement (toutes les 3 h, au retour dans l'app, si vous avez bougé de 2 km et que la permission est déjà accordée). La position reste sur le téléphone ; une version arrondie (≈ 1 km) est envoyée à l'API météo, et à Toma (serveur) pour qu'il réponde sur la météo de l'endroit où vous êtes ; sans GPS, il utilise la région choisie. Le GPS ne marche pas si l'app est ouverte comme un fichier (WhatsApp) ni dans la page claude.ai : il faut une adresse `https://`.
- **Météo :** les modèles ont une résolution de 9 à 25 km, donc la pluie locale reste indicative. Open-Meteo gratuit : usage non commercial, environ 10 000 appels par jour ; au-delà ou en commercial, plan payant.
- **Sécurité du serveur :** limite de débit par IP et de taille des requêtes. Avant un vrai pilote : authentification, CORS restreint, test sur vrais téléphones, relecture du créole, validation par un agronome.
- **Pesticides :** Toma n'en recommande aucun ; baz 1990 la gen pwodui ki ka entèdi kounye a.

## 7. Licences et crédits

Voir `NOTICE.txt`. Oswald (reconnaissance vocale) : Apache-2.0. Fatiman (voix) : CC-BY-4.0, crédit jsbeaudry. Makandal : conditions Gemma. `oswald.py`, `fatiman.py`, `kreyol_text.py` et `tools.json` viennent du Space *The-Trio-Serie* (jsbeaudry). Le code de BèlRekòt n'a pas encore de licence : à choisir avant de publier.

## Aksesibilite (vizyon)
Paramèt > Aparans: gwosè tèks (Nòmal / Gran / Trè gran), kontras segondè (limyè ak nwa), tèks an gra, mwens animasyon.
Chak repons Toma gen yon bouton « Koute » pou li l byen fò. Paramèt yo sove nan backup la.

## Vitès vwa a (latans)
- Sèvè: kach chak fraz (memwa + disk `/tmp/belrekot_tts`), chofe Fatiman ak pre-jenere fraz komen yo nan background apre chajman.
- Navigatè: kach audio (memwa + Cache API), premye moso a kout (~60 karaktè) pou son an kòmanse pi vit, epi 2 moso swivan yo prechaje pandan lekti a. Menm fraz la (bouton « Koute », salitasyon) jwe san rezo.

## Kopi sekou (amelyore)
Aperçu avan restorasyon (dat, vil, konbyen konvèsasyon/nòt nouvo), bouton « Defèt dènye restorasyon an », rezime sa ki nan telefòn nan, epi demann estokaj pèsistan pou navigatè a pa efase done yo.

## Tiyo (v46)
Chak gid verifye kont paj reyèl la (320 px, tèks Trè gran). Bilè a pa kouvri eleman an ankò: pou gwo eleman li kanpe anba, epi paj la monte si sa nesesè. Etap nouvo: bouton « Koute », Aparans, Kopi sekou (rezime, fichye, apèsi).

## Vwa (v47)
Paramèt > Vwa > « Kalite vwa »: Natirèl (Fatiman, ~1,6× tan reyèl sou Colab, li kouri sou CPU) oswa Rapid (vwa telefòn nan, tousuit). Premye moso vwa a vin pi kout (~45 karaktè).

## Latans (v48, sèvè)
Gemini: réflexion koupe (thinkingBudget 0, retire otomatikman si modèl la refize), repons 2–4 fraz (max 500 token), kach repons 5 min (menm kesyon + kontèks), kach move tan 5 min, Oswald chofe nan startup. Varyab: BELREKOT_ANS_TTL (segonn).

## Vwa ki kanpe nan mitan fraz (v49)
Kòz yo: (1) Fatiman te gen yon limit longè ki te two kout pou vwa dousman (TOKENS_PER_SECOND 3 → 2,2, padding 2 → 3 s); (2) yon moso ki echwe oswa yon odyo ki koupe te sote an silans; (3) revèy sekirite a te gen yon dire fiks. Kounye a: 1 nouvo eseye pou chak moso, epi si l toujou echwe, vwa telefòn nan li tout rès repons lan; revèy la relanse a chak moso.

## Polis (v51)
Poppins (SIL OFL) enkòpore nan fichye a (3 pwa: 400, 500, 600–800 = gra; ~40 Ko). Li toujou la, menm san entènèt. Pa gen apèl Google Fonts ankò.

## Jounal jaden (v54)
- Anplasman: rezime sou Tan (« Jaden mwen »: jou depi w plante pou chak plant), yon ranje « Jounal <plant> » sou chak fich plant (plant lan preselekte), epi paj konplè a toujou nan Plant > Jounal jaden mwen.
- Paj la: rezime pa plant (jou depi plantasyon), filtre pa plant, fraz rapid pou ranpli nòt la (selon kalite nòt la), tiyo ajou.

## Splash screen (v55)
Ekran akèy entèn retire (v116) : se sèl splash sistèm lan ki rete.

## Salitasyon (v56)
Anlè Tan: « Bonjou » (anvan midi) oswa « Bonswa » (apre midi) + non itilizatè a + dat. Non an opsyonèl, li mete nan Paramèt > Non ou (oswa lyen « Ki non ou ? » sou salitasyon an), li rete sou telefòn nan epi li antre nan kopi sekou a. Toma pa konn non an (pa voye bay sèvè).

## v57 — En-tête Tan
- Le bandeau « BèlRekòt / Asistan pou kiltivatè ayisyen » est retiré de la page Tan : la salutation (Bonjou/Bonswa + nom) occupe l'en-tête, à côté du bouton « ? ». Gain ≈ 60 px de hauteur.

## v58 — Page Tan
- Badge « Done demo » + bouton « Eseye ankò » (relance la météo) ; heure de mise à jour quand les données sont en direct.
- Icône lune entre 18 h et 6 h ; carte conseil plus compacte (Toma 44 px) ; icônes distinctes (pluie / feuille) ; ordre : alertes, 5 jours, journal.

## v59 — Pale et Plant
- Pale : salutation selon l'heure + prénom, suggestions contextuelles (heure, météo, journal), rappel des icônes (nouvelle conversation / historique / photo), zone de saisie en bas d'écran, prénom envoyé au serveur (`name`, facultatif) pour personnaliser Toma.
- Plant : emoji par plante, recherche raccourcie, icône feuille pour le journal. (Filtres par groupe, « Plant mwen yo » et « Fich konplè » retirés à la demande.)
- Non ffèt : gwo bouton mikwo (decide pa fè l).

## v61 — Interrupteurs
- Réglages oui/non (Kontras segondè, Tèks an gra, Mwens animasyon, Vwa Toma) : vrais interrupteurs `role="switch"` avec libellé, description et état « Limen / Fèmen » (pas seulement la couleur). Choix à 3 états ou plus (thème, taille, mode économique) restent en boutons.

## v62 — Jounal et Dyagnostik
- Jounal : types de note en grille 2 colonnes égales ; champs Plant/Dat alignés (même largeur) ; phrases rapides distinguées (pointillé + titre « Fraz rapid »).
- Dyagnostik : coche ✓ sur les symptômes sélectionnés (pas seulement la couleur).

## v63 — Dyagnostik et fiches
- Étape 3 « Analize » ne se coche qu'après un résultat ; bouton Analize collant au-dessus de la barre de navigation ; bouton « Koute rezilta a » (lecture vocale du résultat, avec « Sispann »).
- Fiche plante : plus de titre en double (nom français + nom latin).

## v64 — Présentation (intro)
- Salutation selon l'heure ; champ « Kijan yo rele w? » (facultatif) à la dernière étape ; bouton « Kòmanse » collant ; bouton « Retounen » sur les étapes 2 et 3.

## v65 — Koneksyon, Kopi sekou, Done mwen
- Mòd ekonomik : liste de choix radio (titre + courte description) au lieu de puces irrégulières ; long paragraphe retiré.
- Kopi sekou : sections « Sove » / « Retounen », boutons pleine largeur, action principale en vert.
- Done mwen : boutons d'effacement en rouge (danger), sections « Efase » / « Wè ankò », message quand il n'y a rien à effacer.

## v66 — Avanse, A pwopo
- Avanse : scénarios de démo en liste de choix radio. A pwopo : sections séparées (Sous done / Konfidansyalite / Pwodui chimik).

## v67 — Tutoriels remis dans l'ordre
- Ordre des étapes = ordre à l'écran (haut → bas). Tan : salutation, météo, « Eseye ankò » (si démo), conseil, 5 jours, journal, région. Pale : suggestions, saisie, micro, photo, écoute, nouvelle conversation, historique. Dyag : plante, photo, symptômes (✓), texte, Analize collant. Résultat : carte, « Koute rezilta a », traitement, signes, prévention. Journal : type, phrases rapides, plante/date, note, sauver, résumé. Paramèt : ordre de la liste (Non ou en premier). Kopi : sauvegarder avant restaurer.

## v68 — Tuto Tan
- L'étape « Tan jodi a » surligne tout le bloc météo (température + pluie + rafale), plus seulement la température.

## v69 — Vocabulaire
- « Sous move tan » → « Sous meteo » ; « Sove » → « Anrejistre » (boutons, messages, tutoriels).

## v77 — Fusion des révisions v69–v76 (revizyon kreyòl)
Intégré depuis les archives v68→v76 (révision linguistique externe) :
- Données : 11 formulations de fiches plantes en créole plus naturel (aucun chiffre modifié) ; dictionnaire agronomique (59 termes, `data/diksyonè_agwonomi_ht.json`) corrigeant « woule anndan » et « Mank eleman nitritif » ; base de variation linguistique pour les 10 départements (`data/varyasyon_lengwistik_ht.json`).
- Serveur : `glossary.py` et `variation.py` branchés sur `lookup_knowledge` et les prompts ; personnalité de Toma refondue (`docs/personnalite-toma.txt`) ; correction « uit san » (8 cents).
- Interface : libellés révisés (Konsènan aplikasyon an, Aparans ak fasilite pou li, Retabli done yo, Nòt yo, Done demonstrasyon, IA, wouze…).
- Tests : 50 questions d'évaluation Toma (`tests/toma_50_kreyol_eval.*`) et tests Python (glossaire, variation, pack d'éval).
Corrections de notre côté : heure/date en créole sans `ht-HT` (non supporté par Chrome → affichait « 02:05 PM » / « November 29, 2026 ») ; règle « première phrase = réponse directe avec chiffres de la fiche » rétablie dans les prompts ; « Sous meteo » conservé.

## Logo
- Logo officiel fourni par l'équipe : `design/logo/belrekot-logo.svg` (mot-symbole « BèlRekòt » en Poppins Bold, vert `#246a34`, deux feuilles sur les « è » et « ò », viewBox 62,1 × 11,4 mm). Intégré (v78).

## v78 — Logo
- Logo BèlRekòt (SVG inline, couleur = `--leaf`, clair/sombre/contraste) en haut à gauche des pages principales, à la manière de WhatsApp/YouTube ; le titre de page reste pour les lecteurs d'écran (`.sr`). Tan : la salutation redescend sous la barre. Écran de démarrage : logo à la place du texte.

## v79 — Splash
- Logo BèlRekòt plus grand et visible dès le début (apparition immédiate), Toma 150 px, durée 2 s (0,8 s en mode calme). Affiché une fois par session.

### v80
- Non an (Kijan yo rele w?) mande sou premye ekran entwodiksyon an; li pa obligatwa, e ou ka chanje l nan Paramèt.

### v81
- "arose" → "wouze", "arozaj" → "awozaj" toupatou nan UI a.

### v82
- Logo header pi piti (17px); bouton ? ale tou dwat.

### v83
- Efè son sentetik (SFX) + vibrasyon kout; bouton "Son efè" nan Paramèt > Vwa.

### v84
- Efè son yo retire (pou kounya).

### v85
- Jounal jaden refè: 7 tip nòt (plante, travay, trètman, obsèvasyon, rekòt, depans, vant), pwen/parcèl, kantite ak inite, montan an goud, rapèl ("Pou fè"), rezime (KPI, bilan, pa plant), filt + rechèch, nòt pa mwa, Modifye/Efase, rapò kopye + CSV. Lajan ak rapèl pa janm ale nan sèvis IA a. Backup konpatib ak ansyen nòt yo.

### v86 (odit)
- Odit: sentaks JS OK, 0 non san defini, 0 id doub, 0 bouton san non (2 chan Sous meteo korije), 0 sib twò piti; fonksyon parent renome parentOf; "mansyèl" -> "pa mwa" nan fich la.

### v87
- Bug "Koneksyon an fèb": kliyan an te montre mesaj sa a pou TOUT erè (sèvè 502/503/429, kle IA manke, tinèl ki chanje). Kounye a li montre vrè kòz la (chatErr). Delè kliyan 40s -> 60s (90s si rezo dousman), pa gen repriz sou delè/429/4xx.

### v88
- Diagnostik chat: lè Toma pa reponn, app la tcheke /api/health epi li montre kòd HTTP la ak kòz la (sèvè kanpe/tinèl mouri vs erè sèvè). Sèvè a: handler jeneral pou erè entèn (JSON + traceback nan konsòl).

### v89
- Paj la rafrechi chak ouvèti: service worker pran paj la sou rezo a DABÒ (max 4 s), kachèt la sèlman si pa gen rezo; sw.js enskri ak updateViaCache:none + update(); rechaje yon fwa otomatikman lè yon nouvo SW pran kontwòl. Sèvè a: Cache-Control no-cache pou paj la ak /sw.js.

### v90
- Bannyè "Ou pa konekte ak entènèt" pa kwè navigator.onLine ankò: li verifye rezo a pou tout bon (probe), li disparèt otomatikman lè rezo a reponn (tcheke chak 8 s, tou lè app la retounen devan, ak apre chak demann ki mache). Meteyo pa bloke ankò pa onLine=false.

### v91 (revizyon ChatGPT, seleksyon)
- Aplike: pwodui -> pwodwi (non), Sidwes (Kayes) -> (Okay), tiyo -> tuto, suiv -> swiv, tou sel -> selman, Tre gran -> Tre gwo, "pozisyon apwoksimatif", "nan pi bon kalite", "Fe yon kopi sekou", "pa gen konvesasyon", "denye done meteyo", ravageurs -> ensek nuizib (fich yo).
- Refize (erè ChatGPT): non fransè nan lis plant yo (se non segondè a, volontè), "Pwen" nan jounal (se pwen/parsèl, pa pri), ou/w (IPN pèmèt w apre vwayèl), majiskil ki soti nan CSS uppercase.
- Poko deside: non rejyon Atibonit (It/Ba) pou yon moun natif valide.

### v92 (revizyon ChatGPT #2, seleksyon)
- Aplike: Berejen -> Berejen (aksan), tretman (IPN) nan etikèt yo, "Ki non ou?", "Pou chak plant", "Nòt yo klase pa mwa", Sous meteo, limen/etenn, pwototip, "se pa yon dyagnostik ki sèten", elatriye.
- Refize: awozaj (n ap kenbe wouze), lavant (kenbe Vant), "pye" pou Pwen, "sèk" pou won, ak chanjman ki pa t bezwen.

### v93
- Ikòn app la: Toma sou fon blan (192 ak 512 piksèl), fon manifest blan.

### v94 (analiz repons IA)
- Sèvè: Markdown retire (plain_ai), repons koupe pa MAX_TOKENS fini sou dènye fraz konplè, delè total 50 s pou bouk zouti yo, pa gen "..." kòm repons, repons ak meteyo pa nan kachèt 5 min, mesaj erè onèt (429 kota, 503 kle, 502 okipe) olye "pa gen entènèt".
- Kliyan: plainAI() retire Markdown sou repons yo.

## v95 — Mikwo a (Toma tande w) pi bon
- Peze mikwo pandan l ap koute = **voye kounye a** (pa abandone); bouton **Anile** pou jete san voye.
- Nivo vwa vivan sou bouton an; seyi silans adapte ak bri anviwon; ignore bri kout; 1,5 s silans = fen.
- Siyal "Se pou ou — m ap koute w…" lè Toma fin reponn epi l ap tann pwochen kesyon an; ti vibrasyon lè l koumanse koute.
- Si sèvè STT a tonbe: 2 eseye, answit repli sou rekonesans telefòn nan; mesaj klè pou chak ka (pa tande w, pa gen mikwo, mikwo bloke).
- Transkripsyon vid konte nan limit 3 eseyi (pa gen bouk enfini).

## v95b — Notebook Colab refait
Cellules 0–7 : vérif GPU/secret/disque, zip propre (remplace le dossier), install, choix auto d'un modèle Gemini existant, serveur relançable, test chat/voix avec ✅/❌, tunnel vérifié + QR + 3 essais, cellule diagnostic (serveur/tunnel/health/journal).

## v96b — Colab : test réel de Gemini
Cellule 3 teste la génération (pas seulement la liste) et choisit un modèle qui répond ; cellule 5 affiche la cause réelle (journal) ; TRUST_PROXY pour le tunnel.

## v96c — Bug Gemini 400
thinkingBudget=0 est refusé par gemini-3.x (400 « invalid argument ») : on envoie thinkingLevel=minimal ; si un 400 survient avec thinkingConfig, on le retire et on réessaie.

## v97 — Modèl maladi pa foto (tomat)
- `server/BelRekot_maladi_tomat.ipynb` : entraîne MobileNetV3 (PlantVillage tomate + tes photos de terrain), évalue honnêtement (matrice de confusion, seuils, photos dégradées), exporte ONNX + JSON (noms créoles à faire relire).
- `server/plant_disease.py` : inférence ONNX sur CPU (~0,1 s), seuil de confiance + marge ; absent = le serveur marche comme avant.
- `/api/diagnose` (POST image_b64) ; dans `/api/chat`, une photo de tomate ajoute un indice pour Gemini ; `/api/health` → `disease_ready`.
- Tests : `tests/test_plant_disease.py` (4).

## v98 — Karte tan ki pi klè + modèl tomat nan paj Dyagnostik
- Tan : "Pi wo jodi a · pi ba · resanti jiska", wotè (Open-Meteo `elevation`), ekè ant modèl yo ("Modèl yo bay 26 a 30°C"), alèt "Gwo chalè" (≥ 34°C oswa resanti ≥ 38°C).
- Dyagnostik : kat "Dezyèm opinyon" ak 3 maladi tomat pi pwobab + %, mesaj onèt si modèl la pa sèten ; sèvè a voye `local` nan repons /api/chat (menm an mòd json).

## v99 — Non lye yo (GPS)
- `PLACES` (≈ 70 lye ayisyen) : etikèt Tan montre lye ki pi pre GPS la (egzanp « GPS · Tomasen »), « bò … » si li pi lwen pase 12 km. Rejyon an kontinye soti nan vil ki pi pre a. Offline, san sèvis ekstèn.
- `data/lye_ayiti.csv` : lis la pou relekti (kolòn `verifye` = non). Koòdone apwoksimatif.

## v99b — Garde-fous (source de vérité)
- `docs/SOURCE-DE-VERITE.md` (code, données actives vs archives, service worker, plan B démo) ; `tools/check.py` (index à jour, SW, données, compilation) ; `app/index.html` porte un en-tête « fichier généré » ; sw = `belrekot-v99` (n'avait pas été monté depuis v95).

## v100b — Etap 5 : entèfas (gid lengwistik v1.1)
- `tests/lint_ui.js` : lint lengwistik sou 333 paj (0 ekè kounye a).
- Inite: « 25 °C » ak espas toupatou (8 kote te kole).
- Mesaj erè senp pou itilizatè a (de pati: sa ki pa mache + sa pou fè) ; detay teknik sèlman ak `?dbg=1`.
- Konstat: « offline » ak « backup/restore » yo se idantifyan kòd / mo kle rechèch, pa tèks vizib ; « Awozaj » (non) konfòm ak gid la. sw = belrekot-v100.

## v101 — Korèksyon v77 (C01, C08–C12)
- C01 : `data/Base_cultures_Haiti_BelRekot_ht.xlsx` regénéré depuis les JSON (6 feuilles, 17 colonnes, vérifié cellule par cellule) via `python3 tools/make_xlsx.py` (`--verify`).
- C08/C12 (belrekot_db), C11 (9 cellules cultures), irige→wouze, C10 : graphie unique « Latibonit » ; garde dans `tools/check.py`.
- Non appliqué (à décider/valider) : C02–C07, C13. sw = belrekot-v101.

## v101b — Hackathon Ayiti AI
- `docs/HACKATHON-AYITI-AI-2026.md` (déclaration jury), `docs/DEMO-3MIN.md`, `docs/CHECKLIST-RENDU.md`, `docs/DEPLOIEMENT.md`, `tools/tag_final.sh`.
- `Dockerfile` + `server/requirements-lite.txt` : image CPU légère ; `server.py` démarre sans `torch` (mode léger : pas de voix locale). Non exécuté dans le bac à sable (pas d'accès à PyPI) : compilé seulement, à tester au premier déploiement.

## v102 — Gid (tutorial) amelyore
- Gid Tan : 8 → 5 etap (pi kout, mwens chans pou itilizatè a sote l).
- Gid otomatik sèlman sou 5 onglè prensipal yo ; sou-paj yo (fich, jou, paramèt…) gen bouton « ? » pou gid la.
- Dyagnostik : konsèy foto (yon sèl fèy, pre, lajounen). Pale : sa ki mache san entènèt.
- Entwodiksyon : 5èm liy « San entènèt » (tèm rezilyans hackathon an). sw = belrekot-v102.

## v103 — Meteyo : eksperyans amelyore
- Kat « Pwochen 24 èdtan » : barèt lapli pa èdtan + fraz (« Lapli ap kòmanse bò 3è aprèmidi, pi fò bò … ») ; done èdtan (Open-Meteo `hourly`, medyàn modèl yo) kenbe nan kachèt, pa mande an mòd ekonomik.
- Bann 5 jou sou paj Tan : jou, ikòn, tanperati, lapli ; yon sèl peze ouvri detay yo.
- sw = belrekot-v103.

## v104 — Pati tanperati
- Gwo chif la kounye a se tanperati **kounye a** (èdtan an kou, medyàn 3 modèl) ; anba li : pi wo / pi ba jodi a, resanti, ak yon ti jòj ki montre kote tanperati kounye a ye ant pi ba ak pi wo. San done èdtan (mòd ekonomik, ofline twò ansyen) : li montre pi wo jodi a kòm anvan. San entènèt : « Estimasyon pou kounye a ».
- Paj 5 jou : chak jou montre tou tanperati minimòm lan. sw = belrekot-v104.

## v105 — Gid Tan mete ajou
- Gid Tan : 6 etap ki gen kat « Pwochen 24 èdtan », bann 5 jou ak tanperati kounye a. Gid yo gen yon nimewo vèsyon (`TUTOV`) : moun ki te deja wè ansyen gid Tan an wè nouvo a yon fwa. Gid 5 jou a mansyone pi wo / pi ba. sw = belrekot-v105.

## v106 — Paj Plant refè (menm style ak paj Tan)
- Ikòn pwòp BèlRekòt pou 31 kilti yo (SVG entegre nan `PLANT_SVG`, fonksyon `cIco`) ranplase emoji sistèm yo : menm dezyen sou tout telefòn, kolore ak kontras bon an mòd klè/fonse. Pou ajoute yon plant : yon nouvo kle nan `PLANT_SVG` (prefiks non kout la, pa egzanp `Mayi`) ; sinon ikòn jèrm (`_`) parèt.
- Paj Plant : kat tèt (konte fich, rechèch, filtè kalite : Sereyal / Rasin / Fwi / Legim / Pwa / Lòt) + kat plant vètikal ak gwo tuile ikòn. Fich yon plant : tèt gwo ikòn + pastiy kalite ak « Fich konplè / Ap verifye ». sw = belrekot-v106.

## v107 — Jounal jaden refè (menm style ak Tan ak Plant)
- Kat tèt ak 3 chif (plant swiv, rapèl, bilan) + **7 tuile ikòn** (Plante, Travay, Tretman, Obsèvasyon, Rekòt, Depans, Vant) : yon sèl peze ouvri fòm nan, ki gen sèlman sa ki nesesè pou tip la. Fòm nan fèmen jiskaske w chwazi yon tuile ; apre w anrejistre, ou wè nòt la dirèkteman nan lis la.
- Chwa plant lan fèt ak **ikòn plant yo** (rezèv yo pi devan), pa ak yon lis deroulan ankò.
- Nòt yo klase **pa jou** (Jodi a, Yè, dat) ak yon boul koulè pa tip ; « Plant mwen yo » : kat orizontal (jou depi plantasyon, rekòt, dènye wouze/tretman) ; filtè yo defile orizontalman.
- Done, rapò (kopye / CSV) ak mòd Toma pa chanje. Gid jounal la refè (TUTOV `plant-jounal` = 2). sw = belrekot-v107.

## v108 — Paj Dyagnostik refè
- **Galri** : bouton « Galri » separe (pa gen `capture`) — anvan, `capture="environment"` te fòse kamera a sèlman sou telefòn yo. « Pran foto » rete pou kamera a.
- **Rekòmanse** : bouton nan ba anba a (efase foto, sa ou chwazi, rezilta) ; ✕ sou foto a ; paj rezilta a gen « Nouvo dyagnostik », « Ajoute nan jounal » (nòt « Obsèvasyon » ak non maladi a) ak « Retounen » ; yon lyen « Dènye rezilta a » sou paj la.
- Nouvo aparans (kat plant ak ikòn, kat foto, kat sentòm) nan menm style ak Tan / Plant / Jounal. Gid dyag refè (TUTOV dyag = 2). sw = belrekot-v108.

## v109 — Ikòn tibèkil yo refè
- Patat (kòb koupe + fèy), Yanm (po vlope, bout koupe ak pwen vyolèt), Manyòk (tranch ak mòso koupe), Malanga (kòm won + ti kòm + fèy) ak Jenjanm (rizòm ak bout jòn koupe + boujon woz) : fòm ki pi rekonèt epi ki pa konfonn youn ak lòt. sw = belrekot-v109.

## v110 — Paramèt redesine
- Kat pwofil anlè (avatar, non, rejyon, eta kopi sekou) ak 3 bouton rapid: tèm, vwa, mòd ekonomik.
- Ranje yo gen ikòn koulè pa gwoup; tout id/handler sa yo rete menm. Tuto param ajoute etap bouton rapid yo (TUTOV param:'2').

## v111 — Gid (tuto) amelyore
- « Sote » sote sèlman gid sa a; « Pa montre ankò » (etap 1) fèmen tout gid yo. Glise dwèt gòch/dwat pou navige. Mesaj « ? » apre premye gid la fini.

## v112 — Gid yo pi bèl
- Nouvo bil: avatar Toma nan yon tuile, ba pwogresyon segmante, bouton Swivan pi gwo, animasyon antre ak ti pulsasyon sou eleman an (respekte « mwens animasyon »).

## v113 — Peaufinage final
- Revue visuelle des 5 onglets (clair/sombre, 390 px, sans débordement), scan des secrets, tests verts; README du jury (docs/HACKATHON-AYITI-AI-2026.md) mis à jour jusqu'à v112.

## v113 — Sou-paj Paramèt
- Chak sou-paj Paramèt gen yon antèt ak ikòn koulè + yon fraz, menm style ak hub la.

## v114 — Notebook tomat plus fiable (sans photos perso)
- `server/BelRekot_maladi_tomat.ipynb` cellule 2b : télécharge **PlantDoc** (photos de tomate prises dehors, ~700) : `train` pour l'entraînement (x3), `test` mis de côté pour un **test terrain honnête** (cellule 5). Classe `pa_tomat` remplie automatiquement (autres plantes PlantDoc + feuilles saines PlantVillage). Photos perso : `UPLOAD = True`.
- Logique de données vérifiée localement (comptes, découpage, test hors entraînement) ; l'entraînement lui-même reste à lancer sur Colab (GPU).
- Correctif : import `files` ajouté à la cellule d export.
- Licences : PlantVillage (CC BY-SA 3.0 d'après le dépôt spMohanty, à confirmer), PlantDoc (CC BY 4.0) : cités dans la section « Transparence ».

## v115 — Plan d'organisation (CLAUDE.md)
- `GPU_SERVER_URL` : diagnostic via serveur GPU déporté, repli silencieux (ONNX local, puis Gemini seul) ; 2 tests ajoutés (pytest 28).
- Photos réduites à 512 px (448 en mode économique), JPEG ~80 % ; Toma « réfléchit » s'affichait déjà pendant l'analyse.
- `.gitignore` complété ; README : URL de démo, section Transparence, outils/licences. **Pas de tag `final-demo`** (à poser après validation).

## v116 — Un seul écran d'accueil
- Splash interne de l'app retiré (le système affiche déjà le sien au lancement de la PWA) : ouverture ~1,3 s plus rapide. `manifest.webmanifest` : `background_color` #eaefe6 (comme le fond de l'app) pour éviter le flash blanc. En mode sombre le splash système reste clair (limite du manifeste).

## v117 — Correctif avatar de Toma
- Le rond vert derrière Toma dans Pale venait d'un conflit de nom CSS (`.av`, ajouté en v110 pour l'avatar du profil Paramèt). Renommé `.pav` : l'avatar de Pale redevient transparent.

## v118 — Écran d'accueil sans rond vert
- Le rond vert derrière Toma dans l'intro est retiré (Toma sur le fond de l'app, comme dans Pale).

## v119 — Installation PWA plus fiable
- `sw.js` : l'installation ne casse plus si un fichier manque (chaque fichier mis en cache séparément).
- `manifest.webmanifest` : `id`, `start_url` « ./ », icônes `any` + `maskable` séparées.
- Paramèt : carte « Mete Toma sou ekran akèy ou » : bouton **Enstale** (Chrome/Edge/Samsung, événement `beforeinstallprompt`) ou **Kijan?** avec les étapes Android/iPhone. Masquée quand l'app est déjà installée.

## v120 — Icônes de cultures plus belles
- Tuiles teintées par catégorie (céréales, racines, fruits, légumes, légumineuses, autres), léger relief et ombre sous l'icône ; s'adapte au thème clair/sombre (`color-mix`).
- 6 icônes redessinées : sorgho, riz, malanga, arachide, haricot, gombo.

## v121 — Conversation vocale plus claire
- Plus de question/réponse périmées pendant l'écoute (la réponse précédente reste, atténuée) ; bulle pour la question, carte défilante pour la réponse de Toma ; halo et bouton colorés par état (écoute vert, réflexion ambre avec points animés, parole bleu) ; « Anile » en bouton ; photo : « Montre m yon foto ».

## v122 — Voix Colab (GPU) sur le lien Render
- `server/voice_proxy.py` + variable `VOICE_SERVER_URL` : le serveur léger (Render) confie `/api/tts` (Fatiman) et `/api/stt` (Oswald) au serveur Colab ; sonde de santé en arrière-plan ; pause de 30 s si le GPU ne répond pas ; repli automatique sur la voix/micro du téléphone.
- App : `probeVoice()` lit `/api/health` (`voice_ready`, `speech_ready`) : sans voix serveur, voix et micro du téléphone tout de suite (plus de 2 essais ratés).
- Notebook Colab : `BELREKOT_RATE=200` (Render envoie tout depuis une seule IP). 4 tests ajoutés (pytest 32).
