/** Post-build guard: every WordPress URL still answers, head parity (title/desc/robots/canonical/H1/JSON-LD), links, images, sitemaps, limits. --soft = report only. */
import { readFileSync, existsSync, readdirSync, statSync } from 'node:fs';
import { seo } from '../src/lib/meta.mjs';
import { affiliate, cilPartnera, jePartner } from '../src/lib/affil.mjs';
const J = (f) => JSON.parse(readFileSync(f, 'utf8')), D = 'dist', B = 'https://kratkerecenze.cz', bad = {};
const err = (k, m) => (bad[k] ??= []).push(m);
const cekaji = readdirSync('src/content/recenze').map((x) => J('src/content/recenze/' + x)).filter((r) => r.date > new Date().toISOString()).map((r) => r.path); // scheduled reviews must not be in the build yet
const live = Object.fromEntries(Object.entries(J('src/data/meta.json')).filter(([p]) => !cekaji.includes(p))), over = J('src/data/seo-overrides.json'), KAT = new Set(J('src/data/kategorie.json').map((k) => k.path));
const OV = new Map(readdirSync('src/content/recenze').map((x) => J('src/content/recenze/' + x)).map((r) => [r.path, r.overeno]));
const files = readdirSync(D, { recursive: true, withFileTypes: true }).filter((f) => f.isFile()).map((f) => `${f.parentPath}/${f.name}`.slice(D.length));
const F = new Set(files), red = new Map(), splat = [];
for (const l of readFileSync('dist/_redirects', 'utf8').trim().split('\n')) { const [a, b, c] = l.split(' '); if (a.endsWith('*')) splat.push([a.slice(0, -1), b, +c]); else red.set(a, [b, +c]); }
const R = (p) => red.get(p) || splat.find(([a]) => p.startsWith(a))?.slice(1);
const je = (p) => F.has(p) || F.has(p.replace(/\/?$/, '/index.html'));
const un = (s) => (s || '').replace(/&amp;/g, '&').replace(/&quot;|&#34;/g, '"').replace(/&#39;|&#x27;/g, "'").replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&nbsp;|\u00a0/g, ' ').replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
// Deliberate changes: archives and pagination that WordPress generated and nobody needs → 301.
const pryc = /^\/(testy\/page|blog_category|uncategorized)\/|^\/tag\/(asus|auto|kamera|dasdasd|how-you-feel)\/|^\/go-/;
let n = 0;
const titulky = new Map(), odkazovane = new Map();
for (const [p, v] of Object.entries(live)) {
	if (v.status === 200) {
		if (!je(p)) { if (pryc.test(p) && R(p)) continue; err('missing page', p); continue; }
		if (R(p)) err('page shadowed by redirect', p);
		const h = readFileSync(D + p + 'index.html', 'utf8'), m = seo(p, live, over, KAT.has(p), OV.get(p)), g = (re) => un((h.match(re) || [])[1]); n++;
		const cmp = (k, a, b) => { if (un(a) !== b) err('diff ' + k, `${p}\n     live ${un(a)}\n     new  ${b}`); };
		cmp('title', m.title, g(/<title>([^]*?)<\/title>/)); cmp('desc', m.desc, g(/<meta name="description" content="([^"]*)"/)); cmp('canonical', m.canonical, g(/<link rel="canonical" href="([^"]*)"/));
		if (/noindex/.test(m.robots) !== /noindex/.test(g(/<meta name="robots" content="([^"]*)"/))) err('diff robots', p);
		if (!/noindex/.test(m.robots)) {
			const t = un(m.title), d = un(m.desc);
			if (t.length > 60) err('title over 60 characters', `${t.length} ${p}`);
			if (d.length < 70 || d.length > 162 || !/[.!?…")]$/.test(d)) err('description short, long or cut off', `${d.length} ${p} …${d.slice(-40)}`);
			(titulky.get(t) ? err('duplicate title', `${p} ${titulky.get(t)}`) : titulky.set(t, p)); const t0 = h.indexOf('<div class="text"'), fig = (h.match(/<figure class="recenze__foto">(?:<a [^>]*>)?<img[^>]*>/) || [''])[0] + (t0 < 0 ? '' : h.slice(t0, h.indexOf('id="zkusenosti"', t0) + 1 || undefined));
			for (const x of fig.replace(/<section class="sedi"[^]*?<\/section>/, '').match(/<img [^>]*>/g) || []) if (!/alt="[^"]*[^"\s]/.test(x) && !/width="1"|imp\.php/.test(x) && /src="\//.test(x)) err('image without alt', `${p} ${(x.match(/src="([^"]+)/) || [])[1]}`);
		}
		if (m.h1) cmp('h1', m.h1, g(/<h1[^>]*>([^]*?)<\/h1>/)); if ((h.match(/<h1[ >]/g) || []).length !== 1) err('h1 count', p);
		const t = new Set([...h.matchAll(/"@type":"(\w+)"/g)].map((x) => x[1]));
		for (const x of m.ld || []) if (!t.has(x) && !['WebPage', 'Article', 'BlogPosting', 'ImageObject', 'Person'].includes(x)) err('missing JSON-LD ' + x, p);
	} else if (v.status >= 300 && v.status < 400) {
		const r = R(p); if (!r) err('missing redirect', p); else { const a = affiliate(new URL(v.to, B).href), b = new URL(r[0], B).href; if (a !== b) err('redirect target', `${p} ${a} → ${b}`); if (r[1] !== v.status) err('redirect code', `${p} ${v.status} → ${r[1]}`); }
	}
}
for (const [a, [b, c]] of red) if (b.startsWith('/') && c !== 200 && !je(b) ) err('redirect to nowhere or chain', `${a} → ${b}`);
for (const [n, { u }] of Object.entries(J('src/data/go.json'))) for (const s of ['', '/']) { const r = R(`/go/${n}${s}`); if (!r || r[1] !== 302 || r[0] !== cilPartnera(u)) err('/go/ target differs from the registry', n); }
const dead = new Map();
for (const f of files.filter((x) => x.endsWith('.html'))) {
	const h = readFileSync(D + f, 'utf8');
	for (const [, u] of h.matchAll(/(?:href|src|content)="((?:https:\/\/kratkerecenze\.cz)?\/(?!\/)[^"#?]*)/g)) { const p = decodeURI(u.replace(B, '') || '/'); if (!je(p) && !R(p) && !p.startsWith('/_pagefind') && p !== '/404/') (dead.get(p) ?? dead.set(p, []).get(p)).push(f); else if (R(p)?.[1] === 301 && !p.endsWith('/feed/') && !/^\/(add-review)/.test(p)) err('internal link through 301', `${p} in ${f}`); }
	const hz = h.replace(/<h2 id="zdroje">[\s\S]*?<\/section>/, ''); // sources link to the official pages directly
	for (const [t, u] of hz.matchAll(/<a [^>]*href="(https?:\/\/[^"]+)"[^>]*>/g)) { const v = un(u); if (affiliate(v) !== v) err('plain link, we have a partner link', `${v} in ${f}`); if (/ class="tlacitko"/.test(t) && !/ data-nase/.test(t) && jePartner(v) !== /rel="[^"]*sponsored/.test(t)) err('rel of button', `${v} in ${f}`); }
	for (const [t, u] of hz.matchAll(/<a [^>]*href="([^"]+)"[^>]*>/g)) { if (cilPartnera(un(u))) err('tracking address in page, use go()', `${u} in ${f}`); if (u.startsWith('/go/') && !/rel="sponsored nofollow/.test(t)) err('/go/ link without rel=sponsored', `${u} in ${f}`); }
	if (/<\/(aside|div|section|p|header)>\s*(0|undefined|null|NaN|false)\s*</.test(h)) err('stray value in page', f);
	if (/<(iframe|img)[^>]*src=""/.test(h)) err('empty src', f); if (/\[\/?(wpsm|rehub|vc_|su_|content-egg)/.test(h)) err('shortcode left', f);
}
for (const f of files.filter((x) => /\/index\.html$/.test(x) && !/^\/(sprava|hledat)\//.test(x))) { const od = f.replace('index.html', ''); for (const [, u] of readFileSync(D + f, 'utf8').matchAll(/<a [^>]*href="(\/[^"#?]*)/g)) if (u !== od) (odkazovane.get(u) ?? odkazovane.set(u, new Set()).get(u)).add(od); }
for (const p of cekaji) if (existsSync(D + p + 'index.html')) err('scheduled review already in the build', p);
for (const r of readdirSync('src/content/recenze').map((x) => J('src/content/recenze/' + x))) if (!cekaji.includes(r.path) && !/noindex/.test(live[r.path]?.robots || '') && (odkazovane.get(r.path)?.size || 0) < 4) err('review with fewer than 4 linking pages', `${r.path} ${odkazovane.get(r.path)?.size || 0}`);
for (const [p, w] of dead) err('dead link or image', `${p} (${w.length}×, ${w[0]})`);
// Every indexable review needs a link from the text of another review or article (template blocks do not count).
const zTextu = new Set(['recenze', 'blog'].flatMap((d) => readdirSync('src/content/' + d).map((x) => J(`src/content/${d}/${x}`))).filter((r) => !cekaji.includes(r.path)).flatMap((r) => [...r.body.matchAll(/href="(?:https:\/\/kratkerecenze\.cz)?(\/[^"#?]+)/g)].map((x) => x[1]).filter((u) => u !== r.path)));
for (const r of readdirSync('src/content/recenze').map((x) => J('src/content/recenze/' + x))) if (!cekaji.includes(r.path) && !/noindex/.test(live[r.path]?.robots || '') && !zTextu.has(r.path)) err('review without a link from any text, add one', r.path);
// Logos are drawn up to 54 CSS px, so anything under 108 px is blurry on a phone. Exceptions: the brand itself publishes nothing sharper.
const MALA_LOGA = new Set(['recenze-brumla-cz', 'recenze-vivaco-cz', 'recenze-enlisted-realisticka-valecna-strilecka-s-taktickym-pristupem', 'recenze-hyponamiru-cz-online-nastroj-pro-rychle-a-vyhodne-sjednani-hypoteky', 'recenze-portu-gallery-investice-do-unikatnich-sberatelskych-predmetu-jednoduse-a-online']);
for (const [s, [f, w, h]] of [...Object.entries(J('src/data/loga.json')), ...Object.entries(J('src/data/znacky.json'))]) { if (Math.max(w, h) < 108 && !MALA_LOGA.has(s)) err('blurry logo, use a sharper source', `${s} ${w}×${h}`); if (!F.has(f)) err('logo file missing', f); else if (statSync(D + f).size > 25600) err('logo over 25 kB', f); }
const vSitemape = new Set();
for (const s of files.filter((f) => /sitemap\d?\.xml$/.test(f))) {
	const now = new Set([...readFileSync(D + s, 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map((x) => x[1].replace(B, '')));
	for (const p of now) if (!je(p) || /noindex/.test(live[p]?.robots || '')) err('sitemap URL not indexable', p);
	now.forEach((p) => vSitemape.add(p));
}
// Sites that refuse automated access: no screenshots possible, the review says so.
const BEZ_PARTNERA = new Set([]); // direct links on purpose, the text must say so
const BEZ_SNIMKU = new Set(['creditea', 'answear', 'rich-meet-beautiful']);
for (const f of readdirSync('src/content/recenze')) { const r = J('src/content/recenze/' + f); if (r.zdroj === 'test' && !r.dukaz) err('review labelled as own test without evidence (field "dukaz")', f); if (!r.overeno) continue;
	if (r.overeno >= '2026-12-23' && (r.faq?.length || 0) < 4) err('re-checked review with fewer than 4 questions', f);
	if (r.overeno >= '2026-12-24' && [...r.body.matchAll(/<img/g)].length < 2 && ![...BEZ_SNIMKU].some((x) => f.includes(x))) err('re-checked review with fewer than 2 pictures in the text', f); // re-checked reviews keep the agreed parts
	if (!/<table/.test(r.body)) err('re-checked review without a table', f); if (!(r.faq?.length >= 3)) err('re-checked review without questions', f); if (!r.zdroje?.length) err('re-checked review without sources', f); if (r.id > 5540) { const im = [...r.body.matchAll(/<img [^>]*>/g)]; if (im.length < 2 || im.some(([t]) => !/alt="[^"]{15,}"/.test(t))) err('new review needs 2+ pictures with alt besides the cover', f); if (!(r.faq?.length >= 4)) err('new review with fewer than 4 questions', f); if (r.body.replace(/<[^>]+>/g, ' ').split(/\s+/).length < 850) err('new review is too short', f); if (!r.nase && !BEZ_PARTNERA.has(f) && !jePartner(affiliate(r.odkaz))) err('new review without a partner link', f); }
	if (new Date(r.modified).toLocaleDateString('sv-SE', { timeZone: 'Europe/Prague' }) < r.overeno) err('re-checked review with an old date', f); }
// Our own sites: owner box on top, no score, no Review markup, no place in any ranking, at most one followed link to the site.
const VLASTNI = /^(kuponmat\.cz|uverko|eroka|kouzelnydeda|alkoholicky|expirovane|sbalit|testjazyka|zaletet|sportstreamy|kurzovyradar|najdihosting|casinoportal|sporteka|hrackarium|damenic|vian|vterinka|slozpc|repasovanyiphone|koupimnic|auty|freespiny|minirenta|pranicky|zlevnilo|zviratkum|jakyinternet|pokector|qrflowy|rankizo|pastguess|kakapo|spinydnes|pixuvo)(\.(cz|eu|com))?$/;
for (const r of readdirSync('src/content/recenze').map((x) => J('src/content/recenze/' + x))) {
	let dom = ''; try { dom = new URL(r.odkaz).hostname.replace(/^www\./, ''); } catch {} // no link
	if (VLASTNI.test(dom) && !r.nase && !/hypoteka-od-ceske-sporitelny/.test(r.path)) err('our own site without "nase"', r.path);
	if (!r.nase || cekaji.includes(r.path)) continue;
	const h = readFileSync(D + r.path + 'index.html', 'utf8'), m = h.slice(h.indexOf('<article'), h.indexOf('</article>'));
	if (!/<aside class="pomoc nase"/.test(m) || m.indexOf('pomoc nase') > m.indexOf('recenze__sloupce')) err('own site without the owner box', r.path);
	if (r.skore || r.kriteria.length || /"@type":"(Review|AggregateRating|Rating)"/.test(h)) err('own site with a score', r.path);
	const silne = [...m.matchAll(/<a [^>]*href="(https?:\/\/[^"]+)"[^>]*>/g)].filter(([t, u]) => new URL(un(u)).hostname.replace(/^www\./, '') === dom && !/rel="[^"]*nofollow/.test(t));
	if (silne.length > 1) err('own site with more than one followed link', `${r.path} ${silne.length}`);
	for (const k of J('src/data/kategorie.json')) if (je(k.path)) { const z = (readFileSync(D + k.path + 'index.html', 'utf8').match(/<ol class="zebricek">[^]*?<\/ol>/) || [''])[0]; if (z.includes(`href="${r.path}"`)) err('own site in a ranking', `${r.path} ${k.path}`); }
	for (const x of readdirSync('src/content/recenze').map((x) => J('src/content/recenze/' + x))) if (x.porovnani?.some((s) => `/${s}/` === r.path)) err('own site in a comparison table', `${r.path} in ${x.path}`);
}
for (const f of readdirSync('seed').filter((x) => /sitemap/.test(x))) for (const [u] of J('seed/' + f)) if (!vSitemape.has(u.replace(B, ''))) err('gone from sitemap', `${f} ${u}`);
if (files.length > 19000) err('limit', files.length); for (const f of files) if (statSync(D + f).size > 25e6) err('file over 25 MB', f);
if (/[\w.]+@(?!kratkerecenze)[\w-]+\.\w+/.test(existsSync('src/data/komentare.local.json') ? readFileSync('src/data/komentare.local.json', 'utf8') : '')) err('e-mail in comments', '');
console.log(`checked ${n} pages, ${files.length} files, ${red.size + splat.length} redirects`);
for (const [k, a] of Object.entries(bad)) { console.log(`\n${k}: ${a.length}`); a.slice(0, process.argv.includes('--all') ? 999 : 8).forEach((x) => console.log('  ', x)); }
if (Object.keys(bad).length && !process.argv.includes('--soft')) process.exit(1);
