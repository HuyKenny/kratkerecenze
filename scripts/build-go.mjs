// src/data/go.json: permanent names of partner links, { name: { u: raw link as written in the content, r?: review id } }. Names are only added, never renamed or removed,
// so a shared /go/ address keeps working. A review's own name follows its "odkaz" when the campaign changes. Runs before build-redirects.mjs.
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
const F = 'src/data/go.json', J = (f) => JSON.parse(readFileSync(f, 'utf8'));
if (!existsSync(F)) writeFileSync(F, '{}\n');
const { cilPartnera, host } = await import('../src/lib/affil.mjs');
const M = J(F), puvodni = JSON.stringify(M);
const slug = (t) => t.normalize('NFKD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/\.(cz|com|sk|eu)$/, '').replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 40).replace(/-$/, '');
const volne = (z) => { let n = z, k = 2; while (M[n]) n = `${z}-${k++}`; return n; };
const slozka = (d) => readdirSync(d).sort().map((f) => J(`${d}/${f}`));
const R = slozka('src/content/recenze').sort((a, b) => a.id - b.id), podleId = new Map(Object.entries(M).filter(([, x]) => x.r).map(([n, x]) => [String(x.r), n]));
for (const r of R) {
	if (!r.odkaz || !cilPartnera(r.odkaz)) continue;
	const n = podleId.get(String(r.id));
	if (n) M[n].u = r.odkaz; else { const z = volne(slug(r.nazev)); M[z] = { u: r.odkaz, r: String(r.id) }; podleId.set(String(r.id), z); }
}
const zname = new Set(Object.values(M).map((x) => cilPartnera(x.u)));
const SIT = /ehub|go2cloud|affilmaster|scaletrk|affiliateport|dognet|awin1|kqzyfj|tkqlhce|jdoqocy|dpbolvw|anrdoezrs|heureka/;
for (const c of [...R, ...slozka('src/content/blog'), ...slozka('src/content/stranky')]) {
	const html = [c.body, ...(c.faq ?? []).map((x) => x[1])].join(' ');
	for (const [, h] of html.matchAll(/<a [^>]*?href="((?:https?:\/)?\/[^"]+)"/g)) {
		const u = h.replace(/&#0?38;|&amp;/g, '&'), cil = cilPartnera(u);
		if (!cil || zname.has(cil)) continue;
		zname.add(cil);
		const z = u.startsWith('/') ? slug(u.replace(/-exit\/?$/, '')) : SIT.test(host(u)) ? podleId.get(String(c.id)) || slug(c.path.replace(/^\/(blog\/)?(recenze-)?|\/$/g, '')) : slug(host(u).split('.').slice(-2).join('.'));
		M[volne(z)] = { u };
	}
}
if (JSON.stringify(M) !== puvodni) writeFileSync(F, JSON.stringify(M, null, 1) + '\n');
console.log('go links', Object.keys(M).length);
