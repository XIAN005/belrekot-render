# BèlRekòt v70 — Revizyon entèfas an kreyòl

## Sa ki te fèt

- Amelyore fraz entwodiksyon Toma a pou yo sonnen pi natirèl epi pou yo pa pwomèt yon dyagnostik sèten.
- Klarifye etikèt ak enstriksyon nan paj Tan, Dyagnostik, Jounal jaden, Paramèt, kopi sekou ak gid premye itilizasyon an.
- Inifye itilizasyon « IA » nan tèks ki vizib pou itilizatè a.
- Ranplase kèk fòmilasyon twò pale oswa ki pa presi, tankou « peze la », « Retounen soti nan fichye » ak « Ajoute nan jounal la ».
- Mete lokalizasyon lè ak dat navigatè a sou `ht-HT` olye `fr-FR`.
- Rejenere `app/index.html` apati `src/BelRekot.html`.

## Verifikasyon

- `python3 build.py`: reyisi.
- `node --check` sou JavaScript entegre a: reyisi.
- `data/cultures_ht.json` ak `data/belrekot_db_ht.json`: toude pase `json.loads`.
- Tès navigatè `tests/smoke.js`: pa t kapab kouri paske Playwright pa enstale nan anviwònman sa a.

## Sa ki poko fèt nan faz sa a

Sa a se yon revizyon tèks entèfas. Li pa reprezante validasyon agronomik fich plant yo, ni yon verifikasyon konplè tout repons IA/Toma yo. Fòk yon moun ki pale kreyòl natif natal revize tèks yo sou yon telefòn reyèl anvan piblikasyon.
