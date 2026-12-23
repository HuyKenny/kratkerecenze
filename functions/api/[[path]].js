// Reader comments API (Cloudflare Pages Functions + D1). Static pages never touch this; see public/_routes.json.
// Secrets: HASH_SALT, ADMIN_PASSWORD, TURNSTILE_SECRET, EMAILIT_API_KEY, ADMIN_EMAIL. Var: MAIL_FROM.
import POSTS from '../../src/data/posts-index.json';

const J = (o, s = 200, h = {}) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex', ...h } });
const E = (s, m) => J({ chyba: m }, s);
const enc = new TextEncoder();
const hmac = async (key, s) => {
	const k = await crypto.subtle.importKey('raw', enc.encode(key), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
	return [...new Uint8Array(await crypto.subtle.sign('HMAC', k, enc.encode(s)))].map((b) => b.toString(16).padStart(2, '0')).join('');
};
const same = (a, b) => { let d = a.length ^ b.length; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i % (b.length || 1)); return d === 0; };
const now = () => Math.floor(Date.now() / 1000);
const VEREJNE = 'id, post, parent, jmeno, text, hvezdy, redakce, ano, ne, datum';

/** Sliding window limiter. Records the attempt; returns false when over the limit. */
async function limit(db, klic, max, okno) {
	const t = now();
	const { n } = await db.prepare('SELECT COUNT(*) n FROM kr_limit WHERE klic = ? AND cas > ?').bind(klic, t - okno).first();
	if (n >= max) return false;
	await db.batch([db.prepare('DELETE FROM kr_limit WHERE cas < ?').bind(t - 86400), db.prepare('INSERT INTO kr_limit (klic, cas) VALUES (?, ?)').bind(klic, t)]);
	return true;
}
async function clovek(env, token, ip) {
	if (!env.TURNSTILE_SECRET) return null; // not configured → everything waits for approval
	if (!token) return false;
	const r = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ secret: env.TURNSTILE_SECRET, response: token, remoteip: ip }) });
	return r.ok && (await r.json()).success === true;
}
async function posta(env, db, k) {
	if (!env.EMAILIT_API_KEY || !env.ADMIN_EMAIL || !env.MAIL_FROM || !(await limit(db, 'mail', 5, 3600))) return;
	const { n } = await db.prepare("SELECT COUNT(*) n FROM kr_comments WHERE stav = 'ceka'").first();
	const p = POSTS[k.post];
	await fetch('https://api.emailit.com/v2/emails', { method: 'POST', headers: { authorization: `Bearer ${env.EMAILIT_API_KEY}`, 'content-type': 'application/json' }, body: JSON.stringify({
		from: env.MAIL_FROM, to: [env.ADMIN_EMAIL], subject: `Krátké recenze: nový komentář čeká na schválení (${p[1]})`,
		text: `${k.jmeno} píše k recenzi ${p[1]}${k.hvezdy ? ` (${k.hvezdy} z 5)` : ''}:\n\n${k.text}\n\nRecenze: https://kratkerecenze.cz${p[0]}\nSchválit nebo smazat: https://kratkerecenze.cz/sprava/\nCelkem čeká: ${n}`, tracking: { loads: false, clicks: false } }) });
}

async function komentar(req, env, ctx, otisk, ip) {
	const b = await req.json().catch(() => null);
	const neslo = E(403, 'Zkušenost se nepodařilo uložit.');
	if (!b || typeof b !== 'object') return neslo;
	// Honeypot has to arrive and be empty; the form has to be open for at least 8 s (same rules as on WordPress).
	if (b.kr_poznamka !== '' || !(Number(b.trvani) >= 8000)) return neslo;
	const s = (v, m) => String(v ?? '').replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f\u200b-\u200f\u202a-\u202e]/g, ' ').trim().slice(0, m + 1);
	const jmeno = s(b.jmeno, 60).replace(/\s+/g, ' '), email = s(b.email, 100).toLowerCase(), text = s(b.text, 4000).replace(/\n{3,}/g, '\n\n');
	const post = Number(b.post), parent = Number(b.parent) || 0;
	if (!POSTS[post]) return neslo;
	if (jmeno.length < 2 || jmeno.length > 60) return E(422, 'Napište jméno nebo přezdívku (2 až 60 znaků).');
	if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(email) || email.length > 100) return E(422, 'Zkontrolujte e-mail.');
	if (text.length < 10) return E(422, 'Napište aspoň jednu větu.');
	if (text.length > 4000) return E(422, 'Text je moc dlouhý, vejdou se 4 000 znaků.');
	if (((text + ' ' + jmeno).match(/https?:\/\/|www\./gi) || []).length > 1) return E(422, 'V komentáři může být nejvýš jeden odkaz.');
	const hvezdy = !parent && Number.isInteger(b.hvezdy) && b.hvezdy >= 1 && b.hvezdy <= 5 ? b.hvezdy : null;
	const h = await clovek(env, b.token, ip);
	if (h === false) return E(403, 'Ověření neprošlo. Načtěte stránku znovu a zkuste to ještě jednou.');
	if (!(await limit(env.DB, 'k:' + otisk, 2, 600))) return E(429, 'Teď to nejde odeslat. Zkuste to prosím za deset minut.');
	if (parent) {
		const p = await env.DB.prepare("SELECT id FROM kr_comments WHERE id = ? AND post = ? AND parent = 0 AND stav = 'ok'").bind(parent, post).first();
		if (!p) return neslo;
	}
	const znam = h && (await env.DB.prepare("SELECT 1 x FROM kr_comments WHERE email = ? AND jmeno = ? AND stav = 'ok' LIMIT 1").bind(email, jmeno).first());
	const k = { post, parent, jmeno, text, hvezdy, datum: new Date().toISOString().slice(0, 19) + 'Z' };
	const stav = znam && !/https?:|www\./i.test(text) ? 'ok' : 'ceka';
	const r = await env.DB.prepare('INSERT INTO kr_comments (post, parent, jmeno, email, text, hvezdy, stav, datum, otisk) VALUES (?,?,?,?,?,?,?,?,?)').bind(post, parent, jmeno, email, text, hvezdy, stav, k.datum, otisk).run();
	if (stav === 'ceka') ctx.waitUntil(posta(env, env.DB, k).catch(() => {}));
	return J({ stav, komentar: stav === 'ok' ? { ...k, id: r.meta.last_row_id, ano: 0, ne: 0, redakce: 0 } : undefined });
}

async function hlas(req, env, otisk) {
	const b = await req.json().catch(() => ({}));
	const id = Number(b?.id), v = b?.hlas === 1 ? 1 : b?.hlas === -1 ? -1 : 0;
	if (!id || !v) return E(400, 'Neplatný hlas.');
	if (!(await limit(env.DB, 'h:' + otisk, 20, 600))) return E(429, 'Příliš mnoho hlasů, zkuste to později.');
	const r = await env.DB.prepare("INSERT OR IGNORE INTO kr_votes (comment, otisk, hlas, cas) SELECT id, ?, ?, ? FROM kr_comments WHERE id = ? AND stav = 'ok'").bind(otisk, v, now(), id).run();
	if (r.meta.changes) await env.DB.prepare(`UPDATE kr_comments SET ${v > 0 ? 'ano = ano + 1' : 'ne = ne + 1'} WHERE id = ?`).bind(id).run();
	const c = await env.DB.prepare("SELECT ano, ne FROM kr_comments WHERE id = ? AND stav = 'ok'").bind(id).first();
	return c ? J({ ...c, novy: !!r.meta.changes }) : E(404, 'Komentář už neexistuje.');
}

const klicS = (env) => env.HASH_SALT + '|' + env.ADMIN_PASSWORD;
async function prihlasen(req, env) {
	const m = (req.headers.get('cookie') || '').match(/(?:^|;\s*)kr_sprava=(\d+)\.([0-9a-f]{64})/);
	return !!m && Number(m[1]) > now() && same(m[2], await hmac(klicS(env), 'sprava:' + m[1]));
}
async function sprava(req, env, co, otisk) {
	if (!env.ADMIN_PASSWORD || env.ADMIN_PASSWORD.length < 12) return E(503, 'Heslo do správy ještě není nastavené (aspoň 12 znaků).');
	const b = req.method === 'POST' ? await req.json().catch(() => ({})) : {};
	const cookie = (v, age) => ({ 'set-cookie': `kr_sprava=${v}; Path=/api/sprava; Max-Age=${age}; HttpOnly; Secure; SameSite=Strict` });
	if (co === 'prihlasit' && req.method === 'POST') {
		if (!(await limit(env.DB, 'p:' + otisk, 5, 900)) || !(await limit(env.DB, 'p:vse', 40, 3600))) return E(429, 'Příliš mnoho pokusů. Zkuste to za čtvrt hodiny.');
		if (!same(await hmac(env.HASH_SALT, String(b.heslo ?? '')), await hmac(env.HASH_SALT, env.ADMIN_PASSWORD))) return E(401, 'Heslo nesedí.');
		const t = now() + 30 * 86400;
		return J({ ok: 1 }, 200, cookie(`${t}.${await hmac(klicS(env), 'sprava:' + t)}`, 30 * 86400));
	}
	if (!(await prihlasen(req, env))) return E(401, 'Přihlaste se.');
	if (co === 'odhlasit' && req.method === 'POST') return J({ ok: 1 }, 200, cookie('x', 0));
	if (co === 'seznam' && req.method === 'GET') {
		const stav = ['ceka', 'ok', 'spam'].find((x) => x === new URL(req.url).searchParams.get('stav')) || 'ceka';
		const { results } = await env.DB.prepare(`SELECT ${VEREJNE}, email, stav FROM kr_comments WHERE stav = ? ORDER BY id DESC LIMIT 100`).bind(stav).all();
		return J({ komentare: results.map((k) => ({ ...k, cesta: POSTS[k.post]?.[0], nazev: POSTS[k.post]?.[1] })) });
	}
	const id = Number(b.id);
	if (co === 'stav' && req.method === 'POST' && id && ['ok', 'spam', 'ceka'].includes(b.stav)) { await env.DB.prepare('UPDATE kr_comments SET stav = ? WHERE id = ?').bind(b.stav, id).run(); return J({ ok: 1 }); }
	if (co === 'smazat' && req.method === 'POST' && id) {
		await env.DB.batch([env.DB.prepare('DELETE FROM kr_votes WHERE comment IN (SELECT id FROM kr_comments WHERE id = ?1 OR parent = ?1)').bind(id), env.DB.prepare('DELETE FROM kr_comments WHERE id = ?1 OR parent = ?1').bind(id)]);
		return J({ ok: 1 });
	}
	if (co === 'odpovedet' && req.method === 'POST' && id) {
		const k = await env.DB.prepare('SELECT id, post, parent FROM kr_comments WHERE id = ?').bind(id).first(), text = String(b.text ?? '').trim().slice(0, 4000);
		if (!k || text.length < 2) return E(422, 'Chybí text odpovědi.');
		await env.DB.batch([env.DB.prepare("UPDATE kr_comments SET stav = 'ok' WHERE id = ?").bind(id), env.DB.prepare("INSERT INTO kr_comments (post, parent, jmeno, text, stav, redakce, datum) VALUES (?,?,'Redakce',?,'ok',1,?)").bind(k.post, k.parent || k.id, text, new Date().toISOString().slice(0, 19) + 'Z')]);
		return J({ ok: 1 });
	}
	return E(404, 'Neznámá akce.');
}

export async function onRequest({ request: req, env, waitUntil, params }) {
	const [a, b] = [].concat(params.path || []);
	if (!env.DB || !env.HASH_SALT) return E(503, 'Komentáře teď nejsou dostupné.');
	if (!['GET', 'POST'].includes(req.method)) return E(405, 'Nepovolená metoda.');
	if (req.method === 'POST') {
		// Cross-site forms cannot send JSON with a matching Origin → no CSRF token needed.
		if (req.headers.get('origin') !== new URL(req.url).origin || !/^application\/json/.test(req.headers.get('content-type') || '')) return E(403, 'Zkušenost se nepodařilo uložit.');
		if (Number(req.headers.get('content-length') || 0) > 20000) return E(413, 'Text je moc dlouhý.');
	}
	const ip = req.headers.get('cf-connecting-ip') || '';
	const otisk = (await hmac(env.HASH_SALT, ip.includes(':') ? ip.split(':').slice(0, 4).join(':') : ip)).slice(0, 32);
	try {
		if (a === 'komentare' && req.method === 'GET') {
			const post = Number(new URL(req.url).searchParams.get('post'));
			if (!POSTS[post]) return E(404, 'Neznámá recenze.');
			const { results } = await env.DB.prepare(`SELECT ${VEREJNE} FROM kr_comments WHERE post = ? AND stav = 'ok' ORDER BY id`).bind(post).all();
			return J({ komentare: results });
		}
		if (a === 'komentar' && req.method === 'POST') return await komentar(req, env, { waitUntil }, otisk, ip);
		if (a === 'hlas' && req.method === 'POST') return await hlas(req, env, otisk);
		if (a === 'sprava') return await sprava(req, env, b, otisk);
	} catch (e) { console.error(e?.message); return E(500, 'Něco se pokazilo. Zkuste to prosím později.'); }
	return E(404, 'Nenalezeno.');
}
