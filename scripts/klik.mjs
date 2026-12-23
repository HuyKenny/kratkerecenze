// Interaction test of the public preview: menu, search, comment form validation (nothing is submitted). node scripts/klik.mjs [base]
import { chromium } from '../../zlevnilo/node_modules/playwright-core/index.mjs';
const B = process.argv[2] || 'https://kratkerecenze.pages.dev', b = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage'] });
let bad = 0; const ok = (n, c) => { bad += !c; console.log(c ? 'ok ' : 'BAD', n); };
const p = await b.newPage({ viewport: { width: 390, height: 844 } }); p.on('pageerror', (e) => ok('JS error ' + e.message, false));
await p.goto(B + '/'); await p.click('.menu-tl'); ok('mobile menu opens', await p.isVisible('#menu')); await p.click('.rozbal >> nth=0'); ok('submenu opens', await p.isVisible('.ma-deti.je-otevrene .pod'));
await p.fill('#q', 'zonky'); await p.press('#q', 'Enter'); await p.waitForSelector('#vysledky li', { timeout: 15000 }); ok('search finds Zonky', /zonky/i.test(await p.textContent('#vysledky li')));
await p.goto(B + '/recenze-sinsay/'); await p.evaluate(() => document.querySelector('#napsat').scrollIntoView()); await p.click('.zk-form textarea'); await p.waitForTimeout(2500); ok('turnstile loaded', await p.evaluate(() => !!window.turnstile));
await p.click('.zk-form button.tlacitko'); ok('empty form explains', /Vyplňte/.test(await p.textContent('.zk-stav'))); await p.click('label[for=h4]'); ok('stars', await p.isChecked('#h4'));
const lcp = async (u) => { const q = await b.newPage({ viewport: { width: 390, height: 844 } }); await q.goto(B + u, { waitUntil: 'load' }); await q.waitForTimeout(800); const r = await q.evaluate(() => new Promise((z) => { let l = 0, c = 0; new PerformanceObserver((e) => e.getEntries().forEach((x) => (l = x.startTime))).observe({ type: 'largest-contentful-paint', buffered: true }); new PerformanceObserver((e) => e.getEntries().forEach((x) => (c += x.value))).observe({ type: 'layout-shift', buffered: true }); setTimeout(() => z({ lcp: Math.round(l), cls: +c.toFixed(3), kB: Math.round(performance.getEntriesByType('resource').reduce((a, x) => a + x.transferSize, 0) / 1024) }), 300); })); console.log(u, JSON.stringify(r)); await q.close(); };
for (const u of ['/', '/recenze-sinsay/', '/finance/pujcky/nebankovni-pujcky/']) await lcp(u);
await b.close(); process.exit(bad ? 1 : 0);
