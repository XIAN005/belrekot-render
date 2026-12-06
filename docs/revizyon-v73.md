# Revizyon v73 — Diksyonè agwonomi kreyòl

## Sa ki ajoute
- `docs/diksyonè-agwonomi-ht.md`: diksyonè editoryal ak 59 tèm agrikòl, definisyon senp, fòm rekòmande, prekosyon sou itilizasyon ak egzanp.
- `data/diksyonè_agwonomi_ht.json`: menm diksyonè a nan fòma estriktire pou zouti lokalizasyon oswa entegrasyon pita.
- Gid lengwistik prensipal la kounye a fè referans ak diksyonè santral la.

## Koreksyon lengwistik ki aplike nan done
- `Fèy yo wouze anndan` vin `Fèy yo woule anndan` nan sentòm ensèk ki souse sèv la; sa korije yon konfizyon ant bay dlo ak woule fèy.
- `Mank angrè` vin `Mank eleman nitritif` nan etikèt dyagnostik karans yo; se plant lan ki manke eleman nitritif, sa pa nesesèman vle di itilizatè a pa mete angrè.

## Verifikasyon
- 59 antre nan diksyonè a.
- JSON diksyonè a ak baz done a chaje san erè.
- 6 tès Python pase (3 tès diksyonè + 3 tès pake evalyasyon Toma).
- `python build.py` reyisi; `app/index.html` rejenere.

## Limit ak sa ki rete
- Diksyonè a se yon pwopozisyon editoryal ki sòti nan tèm ki deja prezan nan fichye pwojè a; li poko valide pa yon panèl editè kreyòl oswa agwonòm.
- Non lokal maladi, ensèk ak plant yo ka varye selon rejyon; pa konsidere tout fòm kòm non popilè inivèsèl.
- Diksyonè a poko konekte otomatikman ak repons IA Toma; etap entegrasyon sa a dwe fèt apre validasyon tèm yo.
- Tès repons modèl IA an dirèk ak tès navigatè pa fèt nan etap sa a.
