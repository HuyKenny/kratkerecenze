// Reader comments: fresh list when the section comes near, form, replies, votes. No user HTML is ever parsed — textContent only.
declare const turnstile: any;
const S = document.getElementById('zkusenosti')!, F = S.querySelector('form')!, post = Number(S.dataset.post), stav = F.querySelector<HTMLElement>('.zk-stav')!;
const otevreno = Date.now();
let parent = 0, widget: string | undefined, nacteno = false;
const mk = (t: string, c = '', x = '') => { const e = document.createElement(t); if (c) e.className = c; if (x) e.textContent = x; return e; };
const cz = (d: string) => new Date(d).toLocaleDateString('cs-CZ', { timeZone: 'Europe/Prague' });
type K = { id: number; parent: number; jmeno: string; text: string; hvezdy: number | null; redakce: number; ano: number; ne: number; datum: string };
function karta(k: K) {
	const li = mk('li'); li.id = `zkusenost-${k.id}`; li.dataset.id = String(k.id);
	const p = mk('p', 'zk-kdo'); p.append(mk('b', '', k.jmeno)); if (k.redakce) p.append(mk('em', '', 'redakce'));
	if (k.hvezdy) { const h = mk('span', 'hvezdy', '★'.repeat(k.hvezdy)); h.setAttribute('role', 'img'); h.setAttribute('aria-label', `${k.hvezdy} z 5`); h.append(mk('i', '', '★'.repeat(5 - k.hvezdy))); p.append(h); }
	const t = mk('time', '', cz(k.datum)); t.setAttribute('datetime', k.datum); p.append(t);
	const d = mk('div', 'zk-text'); k.text.split(/\n+/).forEach((x) => d.append(mk('p', '', x)));
	li.append(p, d);
	if (!k.parent) {
		const a = mk('p', 'zk-akce');
		for (const [n, v] of [['Užitečné ', '1'], ['Neužitečné ', '-1']]) { const b = mk('button', '', n) as HTMLButtonElement; b.type = 'button'; b.dataset.hlas = v; b.append(mk('span')); a.append(b); }
		const o = mk('button', '', 'Odpovědět') as HTMLButtonElement; o.type = 'button'; o.dataset.odpovedet = ''; a.append(o); li.append(a);
	}
	return li;
}
const pocty = (li: Element, k: { ano: number; ne: number }) => { const s = li.querySelectorAll(':scope > .zk-akce span'); if (s.length) { s[0].textContent = k.ano ? String(k.ano) : ''; s[1].textContent = k.ne ? String(k.ne) : ''; } };
function vloz(k: K) {
	if (document.getElementById(`zkusenost-${k.id}`)) return;
	const li = karta(k);
	if (!k.parent) { S.querySelector('.zk-seznam')!.prepend(li); S.querySelector('.zk-prazdno')?.remove(); return; }
	const r = document.getElementById(`zkusenost-${k.parent}`); if (!r) return;
	let ol = r.querySelector(':scope > ol'); if (!ol) { ol = mk('ol'); r.append(ol); } ol.append(li);
}
async function nacti() {
	if (nacteno) return; nacteno = true;
	try {
		const r = await fetch(`/api/komentare?post=${post}`); if (!r.ok) return;
		const K = (await r.json()).komentare as K[], zive = new Set(K.map((k) => String(k.id)));
		S.querySelectorAll<HTMLElement>('.zk-seznam li[data-id]').forEach((li) => { if (!zive.has(li.dataset.id!)) li.remove(); });
		for (const k of K) { vloz(k); const li = document.getElementById(`zkusenost-${k.id}`); if (li) pocty(li, k); }
	} catch { /* baked comments stay */ }
}
function overeni() {
	const key = import.meta.env.PUBLIC_TURNSTILE_KEY; if (!key || widget !== undefined) return; widget = '';
	(window as any).krTurnstile = () => { widget = turnstile.render(F.querySelector('.zk-turnstile'), { sitekey: key, language: 'cs', appearance: 'interaction-only' }); };
	const s = document.createElement('script'); s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=krTurnstile'; s.async = true; document.head.append(s);
}
new IntersectionObserver((e, o) => { if (e.some((x) => x.isIntersecting)) { o.disconnect(); nacti(); } }, { rootMargin: '300px' }).observe(S);
F.addEventListener('focusin', overeni, { once: true });
const posli = async (u: string, b: unknown) => { const r = await fetch(u, { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) }); return { ok: r.ok, d: await r.json().catch(() => ({ chyba: 'Něco se pokazilo.' })) }; };
const odp = F.querySelector<HTMLElement>('.zk-odpoved')!, hv = F.querySelector<HTMLElement>('.zk-hvezdy')!;
const odpoved = (id: number, jmeno = '') => { parent = id; odp.hidden = !id; hv.hidden = !!id; odp.querySelector('b')!.textContent = jmeno; };
odp.querySelector('button')!.addEventListener('click', () => odpoved(0));
S.addEventListener('click', async (e) => {
	const b = (e.target as Element).closest<HTMLButtonElement>('button'), li = b?.closest<HTMLElement>('li[data-id]'); if (!b || !li) return;
	if (b.dataset.odpovedet !== undefined) { odpoved(Number(li.dataset.id), li.querySelector('.zk-kdo b')!.textContent!); F.scrollIntoView({ block: 'center' }); F.querySelector('textarea')!.focus({ preventScroll: true }); return; }
	if (!b.dataset.hlas) return;
	const A = li.querySelectorAll<HTMLButtonElement>(':scope > .zk-akce button[data-hlas]'); A.forEach((x) => (x.disabled = true));
	const { ok, d } = await posli('/api/hlas', { id: Number(li.dataset.id), hlas: Number(b.dataset.hlas) }).catch(() => ({ ok: false, d: {} as any }));
	if (ok) { pocty(li, d); b.setAttribute('aria-pressed', 'true'); } else A.forEach((x) => (x.disabled = false));
});
const rekni = (t: string, chyba = false) => { stav.textContent = t; stav.classList.toggle('chyba', chyba); };
F.addEventListener('submit', async (e) => {
	e.preventDefault(); const f = new FormData(F), g = (n: string) => String(f.get(n) ?? ''), tl = F.querySelector<HTMLButtonElement>('button.tlacitko')!;
	const z = [...F.querySelectorAll<HTMLInputElement>('[required]')].find((x) => !x.checkValidity()); if (z) { rekni(z.type === 'email' ? 'Zkontrolujte e-mail.' : 'Vyplňte prosím text, jméno i e-mail.', true); z.focus(); return; }
	const trvani = Date.now() - otevreno; if (trvani < 8000) { rekni('Moment, zkuste to za pár vteřin.', true); return; }
	tl.disabled = true; rekni('Odesílám…');
	try {
		const { ok, d } = await posli('/api/komentar', { post, parent, jmeno: g('jmeno'), email: g('email'), text: g('text'), hvezdy: Number(g('hvezdy')) || null, kr_poznamka: g('kr_poznamka'), trvani, token: widget ? turnstile.getResponse(widget) : '' });
		if (!ok) rekni(d.chyba, true);
		else { rekni(d.stav === 'ok' ? 'Děkujeme, komentář je na webu.' : 'Děkujeme. Komentář zveřejníme, jakmile ho schválíme.'); if (d.komentar) vloz(d.komentar); F.querySelector('textarea')!.value = ''; odpoved(0); }
	} catch { rekni('Nepodařilo se spojit se serverem. Zkuste to prosím znovu.', true); }
	if (widget) turnstile.reset(widget); tl.disabled = false;
});
