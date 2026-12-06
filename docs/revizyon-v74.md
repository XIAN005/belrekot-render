# Revizyon v74 — Entegrasyon diksyonè a nan Toma

## Sa ki chanje
- Nouvo modil `server/glossary.py` chaje diksyonè estriktire a dirèkteman nan `data/diksyonè_agwonomi_ht.json`.
- Zouti `lookup_knowledge` la kounye a ajoute jiska de antre diksyonè ki koresponn ak tèm itilizatè a mansyone, anplis fich agrikòl ki pi byen matche yo.
- Enstriksyon santral Toma (Makandal ak Gemini) mande li suiv fòm rekòmande yo lè zouti a retounen yon antre diksyonè.
- Chemen analiz foto Claude resevwa menm règ vokabilè a.
- Enstriksyon Toma nan entèfas la resevwa prensipal distenksyon vokabilè yo pou chemen ki pa pase nan sèvè a.
- Pa gen ranplasman otomatik nan tèks done yo: sa evite chanje sans agronomik oswa fraz selon kontèks.

## Verifikasyon
- Tès diksyonè ak entegrasyon.
- Konpilasyon Python pou modil sèvè yo.
- Rejenere `app/index.html` avèk `python build.py`.
- Tès sentaks JavaScript ak tès estrikti ki deja nan pwojè a.

## Limit
- Tès sa yo verifye chajman, rekiperasyon tèm ak prezans règ nan prompt la; yo pa mezire kalite repons yon modèl IA an dirèk.
- Tèm ak definisyon yo toujou bezwen validasyon yon editè kreyòl ak yon agwonòm.
- Entegrasyon an bay konsèy vokabilè lè yon tèm parèt klèman nan kesyon an; li pa fòse modèl la ranplase tout sinonim nan tout fraz.
