// Screenshots of dist/ or a live URL: node scripts/shots.mjs [base] [out dir]
import { chromium } from '../../zlevnilo/node_modules/playwright-core/index.mjs';
import { mkdirSync } from 'node:fs';
const B = process.argv[2] || 'http://127.0.0.1:8766', O = process.argv[3] || 'shots'; mkdirSync(O, { recursive: true });
const P = { home: '/', recenze: '/recenze-sinsay/', kat: '/finance/pujcky/nebankovni-pujcky/', sekce: '/elektronika/', blog: '/blog/', kategorie: '/kategorie/', diskuse: '/blog/vyhodny-raiffeisenbank-ucet-bonus-s-moznosti-ziskat-az-3-000-kc/' };
const only = (process.argv[4] || '').split(',').filter(Boolean);
const b = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox', '--disable-gpu', '--disable-dev-shm-usage', '--hide-scrollbars'] });
for (const [n, w] of [['pc', 1440], ['tab', 768], ['mob', 390]]) {
	const c = await b.newContext({ viewport: { width: w, height: 900 }, isMobile: w < 500 });
	const p = await c.newPage(); p.on('pageerror', (e) => console.log('JS', n, e.message)); p.on('response', (r) => { if (r.status() >= 400 && !/api|_pagefind/.test(r.url())) console.log(r.status(), r.url()); });
	for (const [k, u] of Object.entries(P)) {
		if (only.length && !only.includes(k)) continue;
		await p.goto(B + u, { waitUntil: 'load' });
		const o = await p.evaluate(() => { document.querySelectorAll('img').forEach((i) => (i.loading = 'eager')); return document.documentElement.scrollWidth - innerWidth; });
		if (o > 1) console.log('OVERFLOW', n, u, o);
		await p.waitForTimeout(250);
		const h = await p.evaluate(() => document.documentElement.scrollHeight);
		await p.screenshot({ path: `${O}/${k}-${n}.png`, fullPage: true, clip: { x: 0, y: 0, width: w, height: Math.min(h, w > 500 ? 2400 : 2600) } });
	}
	await c.close();
}
await b.close();
