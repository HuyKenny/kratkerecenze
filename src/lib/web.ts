// Menu, affiliate click measuring, e-mail address, delayed GA4 (same ID and timing as on WordPress).
const $ = (s: string, r: ParentNode = document) => r.querySelector<HTMLElement>(s);
const mt = $('.menu-tl');
mt?.addEventListener('click', () => mt.setAttribute('aria-expanded', String($('#menu')!.classList.toggle('je-otevrene'))));
document.querySelectorAll<HTMLElement>('.rozbal').forEach((b) => b.addEventListener('click', () => {
	const li = b.parentElement!, on = !li.classList.contains('je-otevrene');
	document.querySelectorAll('.ma-deti.je-otevrene').forEach((x) => { x.classList.remove('je-otevrene'); $('.rozbal', x)!.setAttribute('aria-expanded', 'false'); });
	li.classList.toggle('je-otevrene', on); b.setAttribute('aria-expanded', String(on));
}));
document.addEventListener('keydown', (e) => { if (e.key === 'Escape') document.querySelectorAll('.je-otevrene').forEach((x) => x.classList.remove('je-otevrene')); });
const p = $('[data-posta]') as HTMLAnchorElement | null;
if (p) p.href = 'mailto:' + [...p.dataset.posta!].reverse().join('');

const w = window as any;
w.dataLayer = w.dataLayer || [];
const gtag = (...a: unknown[]) => { (function () { w.dataLayer.push(arguments); } as any)(...a); };
if (location.hostname === 'kratkerecenze.cz') {
	let ok = false;
	const start = () => {
		if (ok) return; ok = true;
		const s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=G-8RZ271HFLD'; document.head.append(s);
		gtag('js', new Date()); gtag('config', 'G-8RZ271HFLD');
	};
	['pointerdown', 'keydown', 'scroll', 'touchstart'].forEach((e) => addEventListener(e, start, { once: true, passive: true }));
	addEventListener('load', () => setTimeout(start, 4000));
}
document.addEventListener('click', (e) => {
	const a = (e.target as Element).closest('a');
	if (!a?.href || !/sponsored|nofollow/.test(a.rel)) return;
	gtag('event', 'affiliate_click', { link_url: a.href, link_domain: a.pathname.startsWith('/go/') ? a.pathname.slice(4) : a.hostname, link_id: a.dataset.m || 'text', link_text: (a.innerText || '').trim().slice(0, 80), page_path: location.pathname });
}, true);
