# Revizyon v75 — Varyasyon lengwistik pou 10 depatman yo

## Rechèch anvan entegrasyon
- Ajoute yon kad rechèch ki baze sou APiCS, Renauld Govain (2022), Valdman/Villeneuve/Siegel (2015), dokiman LDC sou kreyòl ayisyen, LangSÉ/UEH ak lis non plant Pl@ntUse.
- Dokimante twa gwo zòn (Nò, Sant, Sid) kòm kad jeneral; Nip make kòm zòn tranzisyon ant Sant ak Sid.
- Mete tout 10 depatman yo nan fichye done a san pretann gen yon atlas aktyalize pou chak depatman.
- Mete senk varyasyon ki gen sous akademik: `kin a + pwonon`, `ake`, `pe + vèb`, `i/y` nan etid Kap Ayisyen, ak `non + la yo` nan kèk varyete sid.
- Pa ajoute okenn non plant, ensèk oswa maladi kòm varyasyon agrikòl rejyonal san temwayaj ak validasyon.

## Entegrasyon
- Nouvo `server/variation.py` chaje baz la epi rekonèt kèk fraz/estrikti espesifik.
- `lookup_knowledge` ajoute seksyon varyasyon ki koresponn ak kesyon an.
- Prompt santral Toma ak chemen analiz foto a resevwa règ pou rekonèt varyasyon san stigmatize, san devine depatman, epi reponn nan kreyòl ekri estanda.
- Enstriksyon entèfas Toma mete menm prensip la pou chemen lokal.
- Pa gen ranplasman otomatik ni klasifikasyon rejyonal otomatik.

## Limit
- Sa se yon premye baz rekonesans ki baze sou sous pibliye, pa yon validasyon teren nan tout 10 depatman yo.
- Zòn yo se kad jeneral; limit yo pa koresponn nèt ak fwontyè administratif, espesyalman nan Nip.
- Tèm agrikòl rejyonal yo rete vid jiskaske gen done kominotè, de temwayaj endepandan, ak validasyon lengwis/agwonòm.
- Tès yo verifye lojik rekonesans ak prezans règ yo, pa kalite tout repons IA an dirèk.
