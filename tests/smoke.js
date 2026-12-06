/* Test de fumée : ouvre toutes les pages de l'app et vérifie qu'il n'y a ni erreur JavaScript,
   ni « undefined » / « NaN » affichés, ni page vide.
   Usage :  (cd app && python3 -m http.server 8766 &)   puis   node tests/smoke.js [http://localhost:8766/index.html]
   Il faut Playwright :  npm i playwright && npx playwright install chromium */
const { chromium } = require('playwright');
const URL = process.argv[2] || 'http://localhost:8766/index.html';

(async () => {
  const browser = await chromium.launch();
  const page = await (await browser.newContext({ viewport: { width: 390, height: 800 } })).newPage();
  const erreurs = [];
  page.on('pageerror', e => erreurs.push('JS: ' + e.message));
  await page.addInitScript(() => { localStorage.setItem('tuto-off', '1'); localStorage.setItem('intro', '1'); });
  await page.route('**/v1/forecast**', r => r.abort());          // météo coupée : l'app doit utiliser sa démo
  await page.route('**/fonts.g*/**', r => r.abort());
  await page.goto(URL, { waitUntil: 'domcontentloaded' });
  await page.waitForTimeout(600);

  const nb = await page.evaluate(() => CROPS.length);
  const routes = ['tan', 'tan-5jou', 'tan-rejyon', 'plant', 'dyag', 'pale', 'param'];
  for (let i = 0; i < 5; i++) routes.push('tan-jou-' + i);
  ['rejyon', 'vwa', 'aparans', 'rezo', 'meteo', 'kopi', 'done', 'avanse', 'apwopo'].forEach(x => routes.push('param-' + x));
  const sujets = ['klima', 'dlo', 'te', 'plante', 'dansite', 'sik', 'atansyon', 'maladi', 'tretman'];
  for (let i = 0; i < nb; i++) { routes.push('plant-' + i); sujets.forEach(s => routes.push(`plant-${i}-${s}`)); }

  const problemes = [];
  for (const r of routes) {
    await page.evaluate(h => { location.hash = '#' + h; }, r);
    await page.waitForTimeout(40);
    const t = await page.evaluate(() => { const v = document.querySelector('#view'); return v ? v.innerText : ''; });
    const hash = await page.evaluate(() => location.hash);
    if (hash !== '#' + r) continue;                              // redirection voulue (sujet vide -> fiche)
    if (t.length < 15 || /undefined|NaN|\[object/.test(t)) problemes.push(r);
  }
  console.log(`${routes.length} pages visitées, ${problemes.length} problème(s)`, problemes.slice(0, 10), erreurs.slice(0, 5));
  await browser.close();
  process.exit(problemes.length || erreurs.length ? 1 : 0);
})();
