const { chromium, devices } = require('playwright');
(async () => {
const base = 'http://127.0.0.1:8765/harness.html';
const out = process.argv[2];
const errs = [];
const browser = await chromium.launch();
async function session(name, ctxOpts, fn) {
  const ctx = await browser.newContext(ctxOpts); const page = await ctx.newPage();
  page.on('console', (m) => { if (m.type() === 'error') errs.push(`[${name}] ${m.text()}`); });
  page.on('pageerror', (e) => errs.push(`[${name}] pageerror ${e.message}`));
  await page.goto(base); await page.waitForFunction(() => window.__ready, null, {timeout: 30000}); await page.waitForTimeout(400);
  await fn(page); await ctx.close();
}
const tabs = ['apercu', 'top10', 'fiche', 'liste', 'idees', 'portefeuille', 'actus', 'apprendre', 'claude'];
await session('desktop', {viewport: {width: 1360, height: 900}, deviceScaleFactor: 1}, async (page) => {
  for (const t of tabs) { await page.click(`#onglets button[data-tab="${t}"]`); await page.waitForTimeout(500); await page.screenshot({path: `${out}/d-${t}.png`, fullPage: true}); }
  await page.click('#onglets button[data-tab="top10"]'); await page.check('#t10-pea'); await page.waitForTimeout(300); await page.screenshot({path: `${out}/d-top10-pea.png`, fullPage: true}); await page.uncheck('#t10-pea');
  await page.click('#onglets button[data-tab="fiche"]'); await page.waitForTimeout(400); await page.locator('#fiche-profil').screenshot({path: `${out}/d-profil.png`}); await page.locator('#fiche-comptes').screenshot({path: `${out}/d-comptes.png`});
  await page.locator('#fiche-avis').screenshot({path: `${out}/d-avis.png`}); await page.click('#ia-go'); await page.waitForTimeout(300); await page.locator('#fiche-ia').screenshot({path: `${out}/d-ia.png`});
  // recherche
  await page.fill('#recherche', 'total'); await page.waitForTimeout(200); await page.keyboard.press('Enter'); await page.waitForTimeout(500);
  await page.screenshot({path: `${out}/d-recherche-total.png`}); await page.locator('#fiche-comptes').screenshot({path: `${out}/d-comptes-total.png`});
  await page.fill('#recherche', 'cac 40'); await page.waitForTimeout(200); await page.keyboard.press('Enter'); await page.waitForTimeout(400); await page.locator('#fiche-profil').screenshot({path: `${out}/d-profil-indice.png`});
  await page.fill('#recherche', 'total'); await page.waitForTimeout(200); await page.keyboard.press('Enter'); await page.waitForTimeout(400);
  // durées
  for (const r of ['max', '5a', '2a']) { await page.click(`#f-periodes button[data-r="${r}"]`); await page.waitForTimeout(300); await page.locator('#fiche-graphique').screenshot({path: `${out}/d-fiche-${r}.png`}); }
  // mesure
  const box = await page.locator('#fiche-graphique .mx-fig svg').boundingBox();
  await page.mouse.move(box.x + box.width * 0.3, box.y + box.height * 0.5); await page.mouse.down(); await page.mouse.move(box.x + box.width * 0.8, box.y + box.height * 0.5, {steps: 8});
  await page.locator('#fiche-graphique').screenshot({path: `${out}/d-mesure.png`}); await page.mouse.up();
  // comparaison
  await page.fill('#cmp-q', 'shell'); await page.waitForTimeout(200); await page.click('#cmp-res button'); await page.fill('#cmp-q', 'BP'); await page.waitForTimeout(200); await page.click('#cmp-res button'); await page.waitForTimeout(300);
  await page.locator('#fiche-graphique').screenshot({path: `${out}/d-compare.png`});
  // alerte + simulateur
  await page.fill('#al-seuil', '100'); await page.click('#al-form button[type=submit]'); await page.waitForTimeout(300);
  await page.fill('#sim-montant', '5000'); await page.waitForTimeout(300);
  await page.locator('#fiche-simulateur').screenshot({path: `${out}/d-simulateur.png`}); await page.locator('#fiche-alerte').screenshot({path: `${out}/d-alerte.png`});
  await page.locator('#point-du-jour').screenshot({path: `${out}/d-pdj.png`});
  await page.click('#onglets button[data-tab="liste"]'); await page.click('#liste th button[data-sort="v_mt"]'); await page.waitForTimeout(300); await page.locator('#liste .mx-card').screenshot({path: `${out}/d-liste-mt.png`});
  // portefeuille
  await page.click('#onglets button[data-tab="portefeuille"]'); await page.waitForTimeout(300);
  await page.fill('#pf-q', 'apple'); await page.waitForTimeout(200); await page.click('#pf-res button'); await page.fill('#pf-montant', '2000'); await page.fill('#pf-raison', 'Test'); await page.click('#pf-form button[type=submit]'); await page.waitForTimeout(300);
  await page.fill('#pf-q', 'schneider'); await page.waitForTimeout(200); await page.click('#pf-res button'); await page.fill('#pf-montant', '3000'); await page.click('#pf-form button[type=submit]'); await page.waitForTimeout(300);
  await page.screenshot({path: `${out}/d-portefeuille-plein.png`, fullPage: true});
  // vente
  await page.click('#pf-positions tbody tr:first-child td:last-child button'); await page.waitForTimeout(300);
  await page.locator('#pf-ventes').screenshot({path: `${out}/d-vente.png`});
  // apprendre quiz
  await page.click('#onglets button[data-tab="apprendre"]'); await page.waitForTimeout(300);
  await page.click('#cours-l1 summary'); await page.click('#cours-l1 .mx-q[data-q="0"] .mx-opts button[data-i="1"]'); await page.waitForTimeout(200);
  await page.locator('#quiz-du-jour .mx-opts button').first().click(); await page.waitForTimeout(200);
  await page.screenshot({path: `${out}/d-apprendre-quiz.png`, fullPage: true});
  // vue ensemble période 1 an + carte SBF
  await page.click('#onglets button[data-tab="apercu"]'); await page.click('#periodes button[data-p="1a"]'); await page.waitForTimeout(400);
  await page.selectOption('#carte-zone', 'SBF'); await page.waitForTimeout(300);
  await page.screenshot({path: `${out}/d-apercu-1a-sbf.png`, fullPage: true});
});
await session('mobile', {...devices['iPhone 13']}, async (page) => {
  for (const t of ['apercu', 'top10', 'fiche', 'portefeuille', 'apprendre']) { await page.click(`#onglets button[data-tab="${t}"]`); await page.waitForTimeout(500); await page.screenshot({path: `${out}/m-${t}.png`, fullPage: true}); }
  const w = await page.evaluate(() => [document.documentElement.scrollWidth, window.innerWidth]); errs.push(`[mobile] largeur page ${w[0]} / écran ${w[1]}`);
});
await browser.close();
console.log(errs.join('\n') || 'aucune erreur');
})();
