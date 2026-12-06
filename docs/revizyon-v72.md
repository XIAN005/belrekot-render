# Revizyon v72 — Seri tès kalite pou Toma

## Sa ki ajoute
- `tests/toma_50_kreyol_eval.md`: plan tès manyèl 50 kesyon an kreyòl, avèk kritè pase, sous baz pwojè a, ak fèy nòt.
- `tests/toma_50_kreyol_eval.json`: menm seri a nan fòma done pou otomatikman trete oswa enpòte nan yon zouti evalyasyon.
- `tests/test_toma_eval_pack.py`: twa tès estrikti ki verifye kantite ka, prezans kesyon/sous/kritè, ak estati tès yo.

## Kouvèti
Kesyon yo kouvri fich plant, rejyon, règ klima, jesyon dlo/tè, dyagnostik, pwoteksyon, limit konesans, sekirite, itilizasyon zouti, kesyon an franse, ak repons vwa.

## Rezilta verifikasyon
- 50 ka tès nan JSON: OK.
- 3 tès estrikti Python: pase.
- `python build.py`: reyisi; `app/index.html` rejenere.
- `node tests/smoke.js`: pa t ka kouri paske Playwright pa enstale nan anviwònman sa a.
- Tès repons Gemini/Makandal/Claude an dirèk: poko fèt; pa gen okenn rezilta modèl ki make kòm pase.

## Pwen pou siveye
- Kèk fich gen fraz sou ensektisid/tretman chimik; enstriksyon Toma entèdi bay non pestisid, dòz oswa melanj.
- Fich plant ki pa nan lis `READY` dwe rete make kòm poko verifye.
- Antre angrè chimik la eskli nan baz konesans Toma; li pa dwe envante dòz.
- Tès meteyo/lè depann de sèvis an dirèk ak aksè kote itilizatè a.
