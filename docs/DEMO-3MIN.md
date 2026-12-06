# Démo en direct — 3 minutes + 2 minutes de questions

Règle du jury : **pas de diapositives pendant la démo**, un vrai parcours, chronomètre en main. Répète 3 fois.

## Le personnage (choisis-en UN, précis)
« **Madan Jozèfa** cultive des tomates à Kenscoff. Elle ne sait pas si elle doit arroser demain, et ses feuilles ont des taches. »  *(change le nom/lieu si tu veux, mais garde une personne précise)*

## Minutage
| Temps | Quoi | Ce que tu montres / dis |
|---|---|---|
| 0:00–0:20 | **L'utilisateur et son problème** | Madan Jozèfa, Kenscoff, tomates, peu de réseau, parle créole, pas d'accès à un agronome. |
| 0:20–1:00 | **Tan** | Ouvre l'app sur téléphone. Météo du lieu (GPS : « Kenscoff »), « Pi wo jodi a / pi ba », conseil d'arrosage : *arose oswa pa arose ?* Dis : trois modèles météo, Toma dit s'ils sont d'accord. |
| 1:00–1:40 | **Dyagnostik (photo)** | Photo d'une feuille de tomate (prépare 2 photos : une qui marche, une floue pour montrer la prudence). Carte « Dezyèm opinyon » : 3 maladies probables + %, message honnête si le modèle hésite. Dis : modèle sur CPU, ~0,1 s. |
| 1:40–2:20 | **Pale (Toma en créole)** | Question à la voix : « Ki lè pou m plante tomat ? ». Toma répond en créole, avec la fiche. |
| 2:20–2:40 | **Résilience** | **Active le mode avion en direct.** Recharge : l'app s'ouvre ; ouvre la fiche tomat ; journal jardin. Dis : « Tout ça marche sans réseau ni serveur. » |
| 2:40–3:00 | **Au-delà d'Haïti** | « Même problème pour les petits agriculteurs créolophones/francophones des Caraïbes et d'Afrique de l'Ouest : changer la langue, la région, les fiches. » |

## Questions probables (réponds court, honnêtement)
- **Le modèle maladie marche-t-il au champ ?** « 99 % sur des photos de labo (PlantVillage). Pas encore validé sur photos de champ ; c'est pour ça que l'app affiche 3 hypothèses et dit quand elle hésite. Prochaine étape : collecter des photos réelles avec des agriculteurs. »
- **Qui a validé les conseils ?** « Les fiches viennent du Mémento de l'agronome et d'Agrodok ; elles ne sont pas encore validées par un agronome haïtien, c'est écrit dans l'app. »
- **Et sans internet ?** Montre le mode avion (déjà fait).
- **Pourquoi Gemini ?** « Qualité en créole + coût ; le serveur peut aussi utiliser un modèle local (Makandal) et la voix locale (Oswald/Fatiman) quand il y a un GPU. »
- **Pas de pesticides ?** « Volontairement : aucun nom de produit ni dose, seulement des pratiques naturelles et un renvoi vers un agronome. »

## Filets de sécurité
1. **Vidéo enregistrée du parcours complet** (2–3 min) sur ton ordinateur ET sur le téléphone.
2. L'app tourne **seule** (sans serveur) : si l'API tombe, montre Tan + fiches + mode avion.
3. Réveille l'hébergeur gratuit 2 min avant ton passage (ouvre l'URL).
4. Batterie chargée, 2e connexion (partage de connexion du téléphone), notifications coupées, luminosité au max.
5. Photos de test déjà dans la galerie ; GPS/lieu déjà autorisé ; micro déjà autorisé.

## Si ça ne marche pas
Dis-le : « Ça ne marche pas encore, voici ce qui manque. » — le guide le préfère à une promesse.
