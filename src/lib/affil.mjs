// Outgoing links: src/data/affil.json maps a shop's host to our tracking link, so every review (old or new) gets it at build time.
// `obchody`: host → template ({url} = the original deep link, networks without it only open the shop); `nahrady`: exact URL → replacement of ended campaigns.
import affil from '../data/affil.json' with { type: 'json' };
const un = (s) => s.replace(/&#0?38;|&amp;/g, '&');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;');
export const host = (u) => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };
export function affiliate(url) {
	const u = un(url), n = affil.nahrady[u];
	if (n) return n;
	const t = affil.obchody[host(u)];
	return t ? t.replace('{url}', encodeURIComponent(u)) : u;
}
const TRACK = /ehub\.cz|go2cloud\.org|affilmaster\.com|scaletrk\.com|affiliateport\.eu|dognet\.|awin1\.com|\/click-\d+-\d+|[?&](a_box|a_aid|idp|haff|btag|ref|referral-code|sid|pid|afid|token|key)=|klient-privede-klienta|\/(referral|partner|track)\/|record\.sazka\.cz|link-pso\.xtb|\/invite\/|get\.wolt\.com|utm_medium=affiliate|q6q55khb/i;
const NASE = /^(spinydnes|uverko|kakapo)\.cz$|^pixuvo\.com$/;
/** Tracking link, referral code own site, or a local pretty link (these are only ever used for partners). */
export const jePartner = (url) => url.startsWith('/') || NASE.test(host(url)) || TRACK.test(un(url));
export const rel = (url) => (jePartner(url) ? 'sponsored nofollow noopener' : 'nofollow noopener');
/** Body HTML: swap shop links, keep the rest of the tag. Links that become partner links get rel=sponsored. */
export const odkazyVTextu = (html) => html.replace(/<a ([^>]*?)href="(https?:\/\/[^"]+)"([^>]*)>/g, (m, a, u, b) => {
	const n = affiliate(u);
	if (n === un(u) && (!TRACK.test(n) || /rel="[^"]*sponsored/.test(m))) return m;
	return `<a ${(a + b).replace(/\s*rel="[^"]*"/, '').trim()} href="${esc(n)}" rel="${rel(n)}">`.replace('<a  ', '<a ');
});
