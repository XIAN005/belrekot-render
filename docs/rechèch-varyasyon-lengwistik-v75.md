# BèlRekòt v75 — Rechèch ak kad validasyon varyasyon lengwistik

## Objektif

BèlRekòt dwe konprann fason moun pale kreyòl nan tout 10 depatman yo. Sa pa vle di envante 10 dyalèk, ni bay chak depatman yon lis mo pa li. Rechèch ki disponib yo dekri sitou twa gwo zòn varyasyon (Nò, Sant, Sid), avèk limit ki travèse fwontyè depatmantal yo.

## Sa rechèch la soutni

1. **Gen varyasyon rejyonal ak sosyal.** APiCS dekri kreyòl ayisyen kòm yon lang ki varye, men li note diferans dyalektal yo pa anpeche konpreyansyon jeneral. Li raple tou gen fòm ki komen atravè varyete yo ak fòm ki espesifik.
2. **Twa gwo zòn se yon kad itil, pa yon kat egzak.** Renauld Govain (2022) dekri zòn Sant, Nò ak Sid. Nan kad jeneral sa a, Nò a gen Latibonit, Sant/Plato Santral, Nò, Nòdès ak Nòdwès; Sant lan gen Lwès, Sidès ak yon pati Nip; Sid la gen Grandans ak sidwès Nip. Otè a presize pa gen etid sistematik konplè sou tout varyasyon yo.
3. **Gen kèk karakteristik ki dokimante.** Sous yo bay egzanp tankou `kin a + pwonon` ak `ake` nan Nò; `pe + vèb` nan Sid; varyasyon pwonon `i/y` nan etid Kap Ayisyen; epi yon konstriksyon pliryèl `non + la yo` nan kèk varyete sid.
4. **Done yo pa egal ak yon sondaj jodi a.** Atlas lengwistik Fattier (1998) rete yon referans enpòtan, men rezime LangSÉ/UEH fè remake done li yo te ranmase nan kòmansman ane 1980 yo, kidonk yon mizajou nesesè.
5. **Non plant yo mande plis prekosyon.** Lis Pl@ntUse la soti nan erbaryòm Ekmann Ministè Agrikilti a, men li melanje non franse rejyonal ak non kreyòl, epi li pa bay toujou kote egzak chak non itilize. Se poutèt sa v75 pa prezante okenn non plant agrikòl kòm varyant depatmantal verifye san lòt prèv.

## Kijan nou kouvri 10 depatman yo

Fichye `data/varyasyon_lengwistik_ht.json` gen tout 10 depatman yo. Li sèvi ak twa gwo zòn kòm **kad rechèch pwovizwa**, pa kòm idantite lengwistik obligatwa:

- **Nò:** Latibonit, Sant/Plato Santral, Nò, Nòdès, Nòdwès.
- **Sant:** Lwès, Sidès, yon pati Nip.
- **Sid:** Grandans, Sid, sidwès Nip.

Nip make kòm zòn ki travèse Sant ak Sid. Nou pa dwe sèvi ak depatman kòm ranplasman pou komin oswa lokalite lè prèv yo pi presi.

## Varyasyon ki antre nan baz rekonesans lan

| Konsèp | Fòm estanda BèlRekòt | Fòm dokimante pou rekonesans | Zòn nan sous yo | Limit |
|---|---|---|---|---|
| Posesif | `pa + pwonon` | `kin a + pwonon` | Nò | Pa sipoze tout moun nan Nò itilize l |
| Prepozisyon | `ak / avèk / avè` | `ake` | Nò | Dokimante nan deskripsyon; verifye aktyalite lokal |
| Aksyon k ap dewoule | `ap + vèb` | `pe + vèb` | Sid | Bezwen nouvo validasyon komin pa komin |
| Pwonon 3yèm pèsonn | `li / l` | `i / y` | Etid Kap Ayisyen | Pa jeneralize tout Nò san prèv |
| Mak pliryèl | `non + yo` | `non + la yo` | Kèk varyete sid | Se yon fòm ki dokimante; pa fè l tounen règ pou tout Sid |

Baz la sèvi pou rekonesans ekspresyon ki ase espesifik. Li pa ranplase tèks itilizatè a, li pa korije fason moun pale, epi li pa dedui depatman moun nan apati yon sèl karakteristik.

## Règ pou Toma

- Rekonèt varyasyon an san rele l fot.
- Pa pase moun nan nan betiz, pa stigmatize aksan oswa gramè li.
- Pa sipoze itilizatè a soti nan yon depatman paske li itilize yon mo.
- Reponn nan kreyòl ekri estanda BèlRekòt la, sof si itilizatè a mande yon rejis diferan.
- Pa envante non plant, ensèk, maladi oswa zouti agrikòl lokal.
- Lè yon tèm lokal gen plizyè sans, mande yon sèl klarifikasyon ki pi itil olye w devine.
- Pa janm kite yon varyasyon lang chanje yon konsèy agronomik oswa yon dyagnostik.

## Plan validasyon teren

Pou chak depatman, ekip la dwe ranmase ekspresyon avèk konsantman volontè nan divès kominote, zòn riral/iben, laj ak metye. Kesyon yo dwe kouvri non plant, pati plant, zouti, travay tè, lapli, ensèk, maladi, semans, rekòt ak mezi.

Pou chak antre:

1. Ekri fòm moun nan itilize a egzakteman jan li pwononse/ekri li.
2. Ekri sans li nan kontèks la, avèk yon egzanp fraz.
3. Note depatman ak komin sèlman si patisipan an dakò; pa kolekte adrès oswa GPS presi.
4. Chèche omwen de temwayaj endepandan anvan mete `verifye`.
5. Fè yon lengwis/editè kreyòl valide fòm nan ak yon agwonòm valide sans agrikòl la.
6. Note dat, sous, kantite temwayaj, nivo konfyans, varyasyon laj/kontèks ak limit jeyografik.

### Estati done

- `dokimante`: gen sous lengwistik ki site fòm nan.
- `kad pwovizwa`: zòn jeneral ki sèvi pou òganize rechèch la.
- `bezwen validasyon teren`: itilizasyon aktyèl la pa verifye pou komin/depatman an.
- `verifye`: sèlman apre de sous endepandan ak validasyon lengwis + agwonòm kote sans lan agrikòl.

## Sous rechèch

- APiCS Online, *Survey chapter: Haitian Creole*: https://apics-online.info/surveys/49
- Renauld Govain (2022), *La question linguistique haïtienne : histoire, usages et description*: https://doi.org/10.13140/RG.2.2.31719.11689
- Valdman, Villeneuve & Siegel (2015), *On the influence of the standard norm of Haitian Creole on the Cap Haïtien dialect*: https://doi.org/10.1075/jpcl.30.1.01val
- *Language Specific Peculiarities Document for Haitian Creole as Spoken in Haiti*: https://catalog.ldc.upenn.edu/docs/LDC2017S03/LSP_201_final.pdf
- LangSÉ / Université d’État d’Haïti, Albert Valdman, *Études sur la variation linguistique du créole haïtien*: https://langse.ueh.edu.ht/resumes-du-colloque/
- Pl@ntUse, *Glossary of plantnames in Haiti*: https://plantuse.plantnet.org/en/Glossary_of_plantnames_in_Haiti
