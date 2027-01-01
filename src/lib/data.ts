import kategorieRaw from '../data/kategorie.json';
import stitkyRaw from '../data/stitky.json';
import metaRaw from '../data/meta.json';
import priorita from '../data/priorita.json';
import over from '../data/seo-overrides.json';
import obrazky from '../data/obrazky.json';
import loga from '../data/loga.json';
import znacky from '../data/znacky.json';
import { seo, ROK } from './meta.mjs';
import { odkazyVTextu } from './affil.mjs';

export type Obr = { src: string; alt: string; w: number; h: number };
export type Kriterium = { nazev: string; hodnota: number | null; zduvodneni?: string; zdroj?: string };
export type Clanek = { id: number; path: string; title: string; date: string; modified: string; cover: Obr | null; toc: [string, string][]; body: string };
export type Recenze = Clanek & { slug: string; nazev: string; cats: number[]; tags: number[]; skore: number | null; shrnuti: string; klady: string[]; zapory: string[]; kriteria: Kriterium[]; zdroj: string; odkaz: string; faq?: [string, string][]; zdroje?: [string, string][]; overeno?: string; porovnani?: string[]; cta?: string; nase?: boolean };
export type Kat = (typeof kategorieRaw)[number];
export type Komentar = { id: number; post: number; parent: number; jmeno: string; text: string; hvezdy: number | null; ano: number; ne: number; datum: string; redakce?: number };

const load = <T,>(g: Record<string, unknown>) => Object.entries(g).map(([f, m]) => ({ slug: f.split('/').pop()!.replace('.json', ''), ...((m as any).default ?? m) })) as T[];
const cas = (a: Clanek, b: Clanek) => (a.date < b.date ? 1 : -1);
/** A review dated in the future stays out of the build (pages, lists, sitemap, search) until the nightly run of that day. */
const DNES = new Date().toISOString();
export const recenze = load<Recenze>(import.meta.glob('../content/recenze/*.json', { eager: true })).filter((r) => r.date <= DNES).sort(cas);
export const blog = load<Clanek & { slug: string }>(import.meta.glob('../content/blog/*.json', { eager: true })).sort(cas).filter((b) => (metaRaw as any)[b.path]?.status === 200);
export const stranky = load<Clanek & { slug: string }>(import.meta.glob('../content/stranky/*.json', { eager: true }));
export const kategorie = kategorieRaw as Kat[];
export const stitky = stitkyRaw;
export { ROK };

const byId = new Map(kategorie.map((k) => [k.id, k]));
export const kat = (id: number) => byId.get(id);
export const deti = (id: number) => kategorie.filter((k) => k.parent === id && pocetV(k.id) > 0).sort((a, b) => pocetV(b.id) - pocetV(a.id));
export const predci = (k: Kat): Kat[] => { const out: Kat[] = []; let p = byId.get(k.parent); while (p) { out.unshift(p); p = byId.get(p.parent); } return out; };
const potomci = (id: number): number[] => [id, ...kategorie.filter((k) => k.parent === id).flatMap((k) => potomci(k.id))];
const cache = new Map<number, Recenze[]>();
/** Sites run by our own team (`nase`): described without a score, never ranked against others, listed on their own. */
export const naseV = (id: number) => { const ids = new Set(potomci(id)); return recenze.filter((r) => r.nase && r.cats.some((c) => ids.has(c))); };
/** Reviews of a category incl. subcategories: by score, unscored ones last (same order as the WP template and its ItemList). */
export function zebricek(id: number): Recenze[] {
	if (!cache.has(id)) {
		const ids = new Set(potomci(id));
		cache.set(id, recenze.filter((r) => !r.nase && r.cats.some((c) => ids.has(c))).sort((a, b) => (b.skore ?? -1) - (a.skore ?? -1) || cas(a, b)));
	}
	return cache.get(id)!;
}
export const pocetV = (id: number) => zebricek(id).length + naseV(id).length;
export const hlavniKat = (r: Recenze) => byId.get(r.cats[0]);
const cesta = (r: Recenze) => r.cats.map((c) => byId.get(c)?.path || '').join(' ');
/** Things people hold in hand show a photo; brands without a logo get a letter, never a shrunken website screenshot. */
export const jeVyrobek = (r: Recenze) => /\/elektronika\/|\/audioknihy\/|\/zdravi\//.test(cesta(r));
export const jeHazard = (r: Recenze) => /\/finance\/(online-kasina|sazkova-kancelar)\/|\/bonusove-portaly\//.test(cesta(r));
/** Slug of the top-level field, used for the mascot. Gambling has none on purpose. */
export const oborKat = (k?: Kat) => (!k || /\/finance\/(online-kasina|sazkova-kancelar)\/|\/bonusove-portaly\//.test(k.path) ? null : (predci(k)[0] ?? k).slug);
export const jePujcka = (r: Recenze) => /\/finance\/pujcky\//.test(cesta(r));

const JE_KAT = new Set(kategorie.map((k) => k.path));

/** Button wording: says what waits on the other side. `cta` in a review wins. Gambling keeps the neutral text. */
const CTA: [RegExp, string][] = [[/\/pujcky\//, 'Zobrazit podmínky půjčky'], [/\/(online-kasina|sazkova-kancelar|bonusove-portaly)\//, 'Zobrazit aktuální nabídku'], [/\/pojisteni\//, 'Spočítat cenu na webu'], [/\/finance\//, 'Podmínky a poplatky na webu'], [/\/e-shopy\//, 'Přejít do obchodu'], [/\/cestovani\//, 'Nabídka a ceny na webu'], [/\/(vpn|streamovani|tarify)\/|^\/nastroje\//, 'Aktuální ceny na webu'], [/\/seznamky\//, 'Přejít na seznamku'], [/\/hry\//, 'Přejít na hru'], [/\/audioknihy\//, 'Zobrazit audioknihu'], [/\/elektronika\/|\/zdravi\//, 'Zobrazit cenu v obchodě']];
export const cta = (r: Recenze) => {
	if (r.cta) return r.cta;
	if (r.nase) return `Otevřít ${r.nazev}`;
	if (/heureka\.cz/.test(r.odkaz)) return 'Porovnat ceny na Heurece';
	const t = CTA.find(([re]) => re.test(cesta(r)))?.[1] ?? 'Přejít na web';
	return /( webu?| obchodu| seznamku| hru)$/.test(t) ? (r.nazev.length <= 24 ? `${t} ${r.nazev}` : t) : t;
};
export const ctaKratce = (r: Recenze) => (/heureka\.cz/.test(r.odkaz) ? 'Porovnat ceny' : jePujcka(r) ? 'Podmínky' : /\/e-shopy\/|\/elektronika\/|\/zdravi\/|\/audioknihy\//.test(cesta(r)) ? 'Do obchodu' : 'Na web');
/** Where to send a reader the review talked out of the shop: best scored rival with a link, own comparison first, then the category. */
export function souper(r: Recenze): Recenze | undefined {
	const ok = (x?: Recenze): x is Recenze => !!x && x.id !== r.id && !!x.odkaz && (x.skore ?? 0) >= 6 && x.klady.length > 0 && !jeHazard(x) && !jePujcka(x);
	const nej = (a: (Recenze | undefined)[]) => a.filter(ok).sort((a, b) => b.skore! - a.skore!)[0];
	return nej((r.porovnani ?? []).map((s) => recenze.find((x) => x.slug === s))) ?? nej(r.cats[0] ? zebricek(r.cats[0]) : []);
}

const OVERENO = new Map(recenze.map((r) => [r.path, r.overeno]));
export const head = (path: string) => seo(path, metaRaw as any, over as any, JE_KAT.has(path), OVERENO.get(path));

/** Pages Google has not indexed yet (written by ~/ai/scripts/kratkerecenze/index_stav.py). They get links first. */
const MIMO = new Set(priorita as string[]);
export const mimoIndex = (r: Recenze) => MIMO.has(r.path);
/** "Podobné recenze" under a review: who compares with it, then its own category (a parent one only when that is empty). Unindexed and least linked reviews first; the counter spreads links evenly. */
const PODOBNE = (() => {
	const vText = new Map<string, number>();
	for (const c of [...recenze, ...blog]) for (const p of new Set([...c.body.matchAll(/href="(\/[^"#?]+)/g)].map((x) => x[1]))) vText.set(p, (vText.get(p) ?? 0) + 1);
	const jde = (r: Recenze) => !jeHazard(r) && !!r.skore && !/noindex/.test(head(r.path).robots || ''), vaha = (r: Recenze) => (vText.get(r.path) ?? 0) - (mimoIndex(r) ? 3 : 0);
	const out = new Map<number, Recenze[]>();
	for (const r of [...recenze].sort((a, b) => a.id - b.id)) {
		if (jeHazard(r)) continue;
		const uz = (x: Recenze) => x.id === r.id || r.porovnani?.includes(x.slug) || r.body.includes(`href="${x.path}`) || jePujcka(x) !== jePujcka(r) || !jde(x);
		const berou = (a: Recenze[], n: number) => a.filter((x) => !uz(x)).sort((a, b) => vaha(a) - vaha(b) || a.id - b.id).slice(0, n);
		const zpet = berou(recenze.filter((x) => x.porovnani?.includes(r.slug)), 2), k = byId.get(r.cats[0]);
		const vse = k ? [zebricek(k.id), ...predci(k).reverse().map((p) => zebricek(p.id))] : [];
		const v = [...zpet];
		for (const [i, z] of vse.entries()) if (v.length < 4 && (!i || !v.length)) v.push(...berou(z.filter((x) => !v.includes(x)), 4 - v.length));
		v.forEach((x) => vText.set(x.path, (vText.get(x.path) ?? 0) + 1)); out.set(r.id, v);
	}
	return out;
})();
export const podobne = (r: Recenze) => PODOBNE.get(r.id) ?? [];

type V = { w: number; h: number; v: number[] };
/** Responsive sources of an upload; the original keeps its WordPress URL. */
export function obr(src: string) {
	const o = (obrazky as Record<string, V>)[src];
	const zaklad = '/img/v' + src.replace('/wp-content/uploads', '').replace(/\.\w+$/, '');
	const v = (o?.v ?? []).map((w) => `${zaklad}-${w}.webp ${Math.min(w, o.w)}w`);
	return { w: o?.w, h: o?.h, srcset: v.length ? v.join(', ') : undefined, maly: v.length ? `${zaklad}-${o.v[0]}.webp` : src };
}
type Znacka = Record<string, [string, number, number]>;
export const logo = (r: Recenze) => (loga as unknown as Znacka)[r.slug];
/** Manufacturer's logo of a reviewed product; one file per brand, map in znacky.json. */
export const znacka = (r: Recenze) => logo(r) ?? (znacky as unknown as Znacka)[r.slug];

/** Body HTML: partner links and responsive images. */
export const telo = (html: string) => odkazyVTextu(html).replace(/<img ([^>]*?)src="([^"]+)"([^>]*?)\/?>/g, (m, a, src, b) => {
	const o = obr(src);
	if (!o.w) return m.replace('<img ', '<img loading="lazy" decoding="async" ');
	const rest = (a + b).replace(/\s(width|height)="\d*"/g, '').trim();
	return `<img src="${src}" ${o.srcset ? `srcset="${o.srcset}${o.w! > 960 ? `, ${src} ${o.w}w` : ''}" sizes="(max-width: 800px) 100vw, 760px" ` : ''}width="${o.w}" height="${o.h}" loading="lazy" decoding="async" ${rest}>`;
});

export const cislo = (n: number) => String(n).replace('.', ',');
export const uroven = (n: number | null) => (!n ? 'zadne' : n >= 7 ? 'dobre' : n >= 5 ? 'stredni' : 'spatne');
export const datum = (d: string) => new Date(d).toLocaleDateString('cs-CZ', { timeZone: 'Europe/Prague' });
export const pocet = (n: number, a: string, b: string, c: string) => `${n} ${n === 1 ? a : n >= 2 && n <= 4 ? b : c}`;
export const maly = (s: string) => s.split(/\s+/).map((x) => (x.length >= 2 && x === x.toUpperCase() && /\p{L}/u.test(x) ? x : x.toLowerCase())).join(' ');
export const odstavce = (s: string) => s.split(/\n{2,}/).map((b) => b.trim()).filter(Boolean).map((b) => (/^<(h\d|ul|ol|p|table|div)/.test(b) ? b.replace(/(<\/h\d>)\s*\n?\s*([^<\s][^]*?)(?=<h\d|$)/g, '$1<p>$2</p>') : `<p>${b}</p>`)).join('');

const kGlob = import.meta.glob('../data/komentare.local.json', { eager: true });
const komentare = ((Object.values(kGlob)[0] as any)?.default ?? []) as Komentar[];
export const komentareK = (post: number) => komentare.filter((k) => k.post === post);
export const vsechnyKomentare = komentare;
/** Reader rating: editorial replies are not counted; AggregateRating only from 3 votes (same rule as before). */
export function souhrn(post: number) {
	const h = komentareK(post).filter((k) => !k.parent && !k.redakce && k.hvezdy).map((k) => k.hvezdy!);
	return h.length ? { pocet: h.length, prumer: Math.round((h.reduce((a, b) => a + b, 0) / h.length) * 10) / 10, rozpad: [5, 4, 3, 2, 1].map((n) => [n, h.filter((x) => x === n).length]) } : null;
}
