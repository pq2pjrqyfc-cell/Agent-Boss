// Sandkassens faste test af dashboardet: kør FØR og EFTER på samme input og mål det, brugeren ser.
// Brug: node scripts/sandkasse/dashboard-test.js /tmp/sandkasse/<test>/foer.html /tmp/sandkasse/<test>/efter.html
// Skriver resultat (JSON) til stdout og skærmbilleder ved siden af filerne. Rører intet andet.
const { chromium } = require('playwright');
const path = require('path');
const { cases, stub } = require('./stub');
const [foer, efter] = process.argv.slice(2);
if (!foer || !efter) { console.error('Brug: dashboard-test.js foer.html efter.html'); process.exit(1); }
const sizes = [{ navn: 'pc-lys', w: 1280, scheme: 'light' }, { navn: 'mobil-moerk', w: 390, scheme: 'dark' }];
const seen = sel => document.querySelectorAll(sel).length ? [...document.querySelectorAll(sel)].filter(e => { const cs = getComputedStyle(e); return cs.display !== 'none' && cs.visibility !== 'hidden' && e.getBoundingClientRect().height > 0; }).length : 0;
async function snapshot(p) {
  return p.evaluate(seenSrc => {
    const seen = eval(seenSrc);
    const c = document.querySelector('#conv'), b = document.querySelector('#convbtn');
    const convVis = !!c && seen('#conv') > 0;
    return {
      pyramide: { boss: seen('#org .bossn'), virksomheder: seen('.con'), agenter: seen('.ag'), stab: seen('.staff') },
      beskedfelt: seen('#msg'), samtaleSynlig: convVis,
      knapPasser: b ? (b.getAttribute('aria-expanded') === String(convVis)) : null,
      bobler: seen('.bub'), panel: seen('#insp.on'), virksomhedsAgenter: seen('.coag'), panelFelt: seen('#cmsg'), skjultMenSynlig: [...document.querySelectorAll('[hidden]')].filter(e => getComputedStyle(e).display !== 'none').map(e => e.id || e.className)
    };
  }, seen.toString());
}
async function run(file, size, browser) {
  const p = await browser.newPage({ viewport: { width: size.w, height: 900 }, colorScheme: size.scheme });
  const fejl = [];
  p.on('pageerror', e => fejl.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error') fejl.push('console: ' + m.text()); });
  await p.addInitScript(stub);
  await p.goto('file://' + path.resolve(file));
  await p.waitForTimeout(1200);
  const res = { start: await snapshot(p), tilfaelde: {} };
  for (const c of cases) {
    const el = (c.open && await p.$(c.open)) || await p.$(`[data-pick="${c.pick}"]`);
    if (!el) { res.tilfaelde[c.navn] = 'mangler'; continue; }
    await el.click(); await p.waitForTimeout(200);
    const trin = [await snapshot(p)];
    if (await p.$('#insp.on')) { await p.click('#iclose'); await p.waitForTimeout(400); trin.push(await snapshot(p)); }
    for (let i = 0; i < 3; i++) { if (await p.$('#convbtn')) { await p.click('#convbtn'); await p.waitForTimeout(250); } trin.push(await snapshot(p)); }
    res.tilfaelde[c.navn] = trin;
  }
  await p.screenshot({ path: file.replace(/\.html$/, `-${size.navn}.png`), fullPage: true });
  res.fejl = fejl; await p.close(); return res;
}
(async () => {
  const browser = await chromium.launch(); const out = {};
  for (const [navn, file] of [['foer', foer], ['efter', efter]]) for (const s of sizes) out[`${navn}/${s.navn}`] = await run(file, s, browser);
  await browser.close();
  // Kort opsummering: hvor mange tjek passer i alt
  const score = r => { let ok = 0, n = 0; for (const t of Object.values(r.tilfaelde)) if (Array.isArray(t)) for (const s of t) { n++; if (s.knapPasser && !s.skjultMenSynlig.length) ok++; } return { passer: ok, af: n, fejl: r.fejl.length }; };
  out.opsummering = Object.fromEntries(Object.entries(out).map(([k, r]) => [k, score(r)]));
  console.log(JSON.stringify(out, null, 1));
})();
