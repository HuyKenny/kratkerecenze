// Outgoing links: src/data/affil.json maps a shop's host to our tracking link, so every review (old or new) gets it at build time.
// `obchody`: host → template ({url} = the original deep link, networks without it only open the shop); `nahrady`: exact URL → replacement of ended campaigns.
// src/data/go.json (scripts/build-go.mjs) gives every partner link a permanent short address /go/<name>; public/_redirects sends it on.
import affil from '../data/affil.json' with { type: 'json' };
import goMapa from '../data/go.json' with { type: 'json' };
import zkratky from '../data/pretty-links.json' with { type: 'json' };
const un = (s) => s.replace(/&#0?38;|&amp;/g, '&');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;');
export const host = (u) => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };
export function affiliate(url) {
	const u = un(url), n = affil.nahrady[u];
	if (n) return n;
	const t = affil.obchody[host(u)];
	return t ? t.replace('{url}', encodeURIComponent(u)) : u;
}
const TRACK = /ehub\.cz|go2cloud\.org|affilmaster\.com|scaletrk\.com|affiliateport\.eu|dognet\.|awin1\.com|\/click-\d+-\d+|[?&](cc|a_box|a_aid|idp|haff|btag|ref|referral-code|sid|pid|afid|token|key)=|klient-privede-klienta|\/(referral|partner|track)\/|record\.sazka\.cz|link-pso\.xtb|\/invite\/|get\.wolt\.com|utm_medium=affiliate|q6q55khb/i;
const NASE = /^(spinydnes|uverko|kakapo)\.cz$|^pixuvo\.com$/;
/** Tracking link, referral code own site, or a local pretty link (these are only ever used for partners). */
export const jePartner = (url) => url.startsWith('/') || NASE.test(host(url)) || TRACK.test(un(url));
export const rel = (url) => (jePartner(url) ? 'sponsored nofollow noopener' : 'nofollow noopener');
const PL = new Map(zkratky.map((l) => [l.slug.replace(/^\/|\/$/g, ''), l.url]));
/** Final tracking address of a raw link or an old local short link ("/nordvpn"); '' = not a partner link. Our own sites stay direct. */
export function cilPartnera(url) {
	const u = un(url).replace('https://kratkerecenze.cz/', '/'), p = u.startsWith('/') ? PL.get(u.replace(/^\/|\/$/g, '')) : u;
	if (!p) return '';
	const c = affiliate(p).replace(/^http:/, 'https:').replace(/^(https:\/\/[^/?#]+)\?/, '$1/?'); // Cloudflare drops redirect rules with a plain http target or without a path
	return NASE.test(host(c)) || !(u.startsWith('/') || TRACK.test(c)) ? '' : c;
}
const jmena = new Map();
for (const [n, { u }] of Object.entries(goMapa)) { const c = cilPartnera(u); if (c && !jmena.has(c)) jmena.set(c, n); }
/** What a page links to: /go/<name> for partners, otherwise the address itself. */
export function go(url) {
	const u = un(url), c = cilPartnera(u);
	if (!c) return affiliate(u);
	if (!jmena.has(c)) throw new Error('missing in go.json, run npm run redirects: ' + u);
	return '/go/' + jmena.get(c);
}
/** Body HTML: swap shop links, keep the rest of the tag. Links that become partner links get rel=sponsored. */
export const odkazyVTextu = (html) => html.replace(/<a ([^>]*?)href="((?:https?:\/)?\/[^"]+)"([^>]*)>/g, (m, a, u, b) => {
	const n = go(u);
	if (n === un(u)) return m;
	return `<a ${(a + b).replace(/\s*rel="[^"]*"/, '').trim()} href="${esc(n)}" rel="${rel(n)}">`.replace('<a  ', '<a ');
});
