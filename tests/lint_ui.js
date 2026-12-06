/* Lint linguistique de l'interface (règles du gid-lengwistik-ht.md, v1.1).
   Visite toutes les pages, lit le texte VISIBLE + aria-label/title/placeholder, et signale :
   termes à éviter, graphies non standard, unités collées au chiffre, fuites techniques.
   Usage : (cd app && python3 -m http.server 8766 &)  puis  node tests/lint_ui.js   — code 1 s'il y a des écarts. */
const { chromium } = require('playwright');
const URL = process.argv[2] || 'http://localhost:8766/index.html';
const RULES = [
  [/\b(offline|online|backup|restore|loading|submit|cancel|error|erreur|server|serveur|timeout)\b/i, 'terme à éviter (gid: san entènèt, kopi sekou, retabli…)'],
  [/\b(awoze|arose|arrose|irrig)\w*/i, 'graphie: utiliser wouze (vèb) / awozaj (non)'],
  [/\b(undefined|NaN|null|JSON|HTTP|stack|exception|traceback)\b|\[object/, 'fuite technique'],
  [/\d(°C|mm|cm|km\/h)(?![\w])/, 'unité collée au chiffre (gid: 25 °C, 600 mm)'],
  [/\bdemo\b/i, 'gid: « done demonstrasyon », pas « demo »'],
  [/\b(diagnostic|diagnostik|dyagnostic)\b/i, 'graphie: Dyagnostik'],
  [/\bparamet(re|er)?s?\b/i, 'graphie: Paramèt'],
  [/ {2,}|\s[,.](?!\.)/, 'espace avant virgule ou point (gid)'],
  [/[a-zà-ÿ]\.[A-ZÀ-Ý]/, 'point sans espace'],
];
(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 390, height: 800 } })).newPage();
  await page.addInitScript(() => { localStorage.setItem('tuto-off', '1'); localStorage.setItem('intro', '1'); });
  await page.route('**/v1/forecast**', r => r.abort()); await page.route('**/fonts.g*/**', r => r.abort());
  await page.goto(URL, { waitUntil: 'domcontentloaded' }); await page.waitForTimeout(600);
  const nb = await page.evaluate(() => CROPS.length);
  const routes = ['tan', 'tan-5jou', 'tan-alet', 'tan-rejyon', 'plant', 'jounal', 'dyag', 'pale', 'param'];
  for (let i = 0; i < 5; i++) routes.push('tan-jou-' + i);
  ['rejyon', 'vwa', 'aparans', 'rezo', 'meteo', 'kopi', 'done', 'avanse', 'apwopo'].forEach(x => routes.push('param-' + x));
  for (let i = 0; i < nb; i++) { routes.push('plant-' + i); ['klima', 'dlo', 'te', 'plante', 'dansite', 'sik', 'atansyon', 'maladi', 'tretman'].forEach(s => routes.push(`plant-${i}-${s}`)); }
  const seen = new Map();
  for (const r of routes) {
    await page.evaluate(h => { location.hash = '#' + h; }, r); await page.waitForTimeout(40);
    const lines = await page.evaluate(() => {
      const out = [], v = document.querySelector('#view') || document.body;
      out.push(...v.innerText.split('\n'));
      v.querySelectorAll('[aria-label],[title],[placeholder]').forEach(e => ['aria-label', 'title', 'placeholder'].forEach(a => e.getAttribute(a) && out.push(e.getAttribute(a))));
      return out.map(s => s.trim()).filter(Boolean);
    });
    for (const l of lines) for (const [re, why] of RULES) { const m = l.match(re); if (m && !seen.has(l + why)) seen.set(l + why, { r, why, l: l.slice(0, 110), m: m[0] }); }
  }
  const all = [...seen.values()];
  const by = {}; all.forEach(x => (by[x.why] = by[x.why] || []).push(x));
  for (const [why, xs] of Object.entries(by)) { console.log(`\n■ ${why} — ${xs.length}`); xs.slice(0, 8).forEach(x => console.log(`   #${x.r}  « ${x.m} »  ${x.l}`)); }
  console.log(`\n${routes.length} pages, ${all.length} écart(s)`); await browser.close(); process.exit(all.length ? 1 : 0);
})();
