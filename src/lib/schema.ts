import videa from '../data/videa.json';
import { type Clanek, type Kat, type Recenze, hlavniKat, kat, predci, souhrn, zebricek } from './data';
export const B = 'https://kratkerecenze.cz';
const ORG = { '@id': `${B}/#organizace` };
const organizace = {
	'@type': 'Organization', ...ORG, name: 'Krátké recenze', alternateName: 'kratkerecenze.cz', url: `${B}/`,
	description: 'Nezávislé recenze služeb, e-shopů a elektroniky. Ke každému hodnocení píšeme i to, co nefunguje.', foundingDate: '2019',
	publishingPrinciples: `${B}/jak-hodnotime/`, ethicsPolicy: `${B}/jak-hodnotime/`,
	founder: { '@type': 'Person', '@id': 'https://huy.cz/#kenny', name: 'Ha Duy Huy', alternateName: 'Kenny', url: 'https://huy.cz/', jobTitle: 'SEO konzultant' },
	logo: { '@type': 'ImageObject', url: `${B}/ikona-512.png`, width: 512, height: 512 },
};
const web = { '@type': 'WebSite', '@id': `${B}/#website`, url: B, name: 'Krátké recenze', alternateName: 'kratkerecenze.cz', publisher: ORG, inLanguage: 'cs' };
const hledani = { ...web, potentialAction: { '@type': 'SearchAction', target: { '@type': 'EntryPoint', urlTemplate: `${B}/hledat/?q={search_term_string}` }, 'query-input': 'required name=search_term_string' } };
const drob = (path: string, L: [string, string][]) => ({ '@type': 'BreadcrumbList', '@id': `${B}${path}#breadcrumb`, itemListElement: [['Domů', '/'] as [string, string], ...L].map(([name, p], i) => ({ '@type': 'ListItem', position: i + 1, item: { '@id': B + p, name } })) });
const graf = (g: unknown[]) => ({ '@context': 'https://schema.org', '@graph': [...g.filter(Boolean), organizace] });
const obrazek = (c: Clanek) => c.cover && { '@type': 'ImageObject', '@id': B + c.cover.src, url: B + c.cover.src, width: c.cover.w, height: c.cover.h, caption: c.cover.alt || undefined, inLanguage: 'cs' };
const stranka = (path: string, name: string, c?: Clanek, typ = 'WebPage') => ({ '@type': typ, '@id': `${B}${path}#webpage`, url: B + path, name, datePublished: c?.date, dateModified: c?.modified, isPartOf: { '@id': web['@id'] }, primaryImageOfPage: c?.cover ? { '@id': B + c.cover.src } : undefined, inLanguage: 'cs', breadcrumb: path === '/' ? undefined : { '@id': `${B}${path}#breadcrumb` } });
const clanek = (path: string, title: string, desc: string, c: Clanek, typ: string, sekce?: string) => ({ '@type': typ, '@id': `${B}${path}#richSnippet`, headline: title.replace(/\s+[-–|]\s+Krátké recenze$/, ''), name: title, description: desc || undefined, datePublished: c.date, dateModified: c.modified, articleSection: sekce, author: ORG, publisher: ORG, isPartOf: { '@id': `${B}${path}#webpage` }, mainEntityOfPage: { '@id': `${B}${path}#webpage` }, image: c.cover ? { '@id': B + c.cover.src } : undefined, inLanguage: 'cs' });
const seznam = (a: string[]) => (a.length ? { '@type': 'ItemList', itemListElement: a.map((name, i) => ({ '@type': 'ListItem', position: i + 1, name })) } : undefined);

function typ(r: Recenze) {
	const p = r.cats.map((c) => kat(c)?.path || '').join(' ');
	if (/\/zabava\/hry\//.test(p)) return 'VideoGame';
	if (/\/audioknihy\//.test(p)) return 'Book';
	if (/\/elektronika\/|\/zdravi\//.test(p)) return 'Product';
	return 'Organization';
}
export function ldRecenze(r: Recenze, m: any) {
	const k = hlavniKat(r), s = souhrn(r.id);
	return graf([web, obrazek(r), drob(r.path, [...(k ? [...predci(k), k].map((x) => [x.name, x.path] as [string, string]) : []), [r.title, r.path]]), stranka(r.path, m.title, r), clanek(r.path, m.title, m.desc, r, 'BlogPosting', k?.name), r.faq?.length && { '@type': 'FAQPage', '@id': `${B}${r.path}#faq`, mainEntity: r.faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a.replace(/<[^>]+>/g, '') } })) }, ...((videa as any)[r.path] ?? []),
		r.skore && {
			'@type': typ(r), '@id': `${B}${r.path}#produkt`, name: r.nazev, description: r.shrnuti || undefined, image: r.cover ? B + r.cover.src : undefined,
			review: { '@type': 'Review', reviewRating: { '@type': 'Rating', ratingValue: r.skore, bestRating: 10, worstRating: 0 }, author: ORG, datePublished: r.date.slice(0, 10), dateModified: r.modified.slice(0, 10), reviewBody: r.shrnuti || undefined, positiveNotes: seznam(r.klady), negativeNotes: seznam(r.zapory) },
			aggregateRating: s && s.pocet >= 3 ? { '@type': 'AggregateRating', ratingValue: s.prumer, ratingCount: s.pocet, bestRating: 5, worstRating: 1 } : undefined,
		}]);
}
export function ldKategorie(k: Kat) {
	const z = zebricek(k.id).filter((r) => r.skore || r.klady.length || r.zapory.length);
	const holy = (s: string) => s.replace(/<[^>]+>/g, '');
	const faq = k.faq.filter((f: any) => f.otazka && f.odpoved);
	return graf([web, stranka(k.path, k.name, undefined, 'CollectionPage'), drob(k.path, [...predci(k), k].map((x) => [x.name, x.path])),
		z.length >= 2 && { '@type': 'ItemList', '@id': `${B}${k.path}#zebricek`, name: k.name, itemListOrder: 'https://schema.org/ItemListOrderDescending', numberOfItems: z.length, itemListElement: z.map((r, i) => ({ '@type': 'ListItem', position: i + 1, url: B + r.path, name: r.nazev })) },
		faq.length && { '@type': 'FAQPage', mainEntity: faq.map((f: any) => ({ '@type': 'Question', name: holy(f.otazka), acceptedAnswer: { '@type': 'Answer', text: holy(f.odpoved) } })) }]);
}
export const ldClanek = (path: string, m: any, c: Clanek, t: 'Article' | 'BlogPosting', L: [string, string][]) => graf([...((videa as any)[path] ?? []), web, obrazek(c), drob(path, L), stranka(path, m.title, c), clanek(path, m.title, m.desc, c, t)]);
export const ldVypis = (path: string, name: string, L: [string, string][]) => graf([web, drob(path, L), stranka(path, name, undefined, 'CollectionPage')]);
export const ldHome = (name: string) => graf([hledani, { ...stranka('/', name, undefined, 'CollectionPage'), about: ORG }]);
