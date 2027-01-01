import { blog, head, kategorie, recenze, stranky, zebricek } from './data';
const B = 'https://kratkerecenze.cz';
const e = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const idx = (p: string) => !/noindex/.test(head(p).robots || '');
type U = { p: string; m?: string; i?: string };
const R = recenze.filter((r) => idx(r.path)).map((r) => ({ p: r.path, m: r.modified, i: r.cover?.src }));
export const mapy: Record<string, U[]> = {
	'post-sitemap1': R.slice(0, 200), 'post-sitemap2': R.slice(200),
	'page-sitemap': [{ p: '/', m: R.map((r) => r.m).sort().at(-1) }, ...stranky.filter((s) => idx(s.path)).map((s) => ({ p: s.path, m: s.modified }))],
	'blog-sitemap': [{ p: '/blog/', m: blog.map((b) => b.modified).sort().at(-1) } as U, ...blog.filter((b) => idx(b.path)).map((b) => ({ p: b.path, m: b.modified, i: b.cover?.src }))],
	'category-sitemap': kategorie.filter((k) => idx(k.path)).map((k) => ({ p: k.path, m: zebricek(k.id).map((r) => r.modified).sort().at(-1) })),
};
const x = (b: string) => new Response('<?xml version="1.0" encoding="UTF-8"?>\n' + b, { headers: { 'content-type': 'application/xml; charset=utf-8' } });
export const mapa = (n: string) => x(`<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n${mapy[n].map((u) => `<url><loc>${B}${u.p}</loc>${u.m ? `<lastmod>${u.m}</lastmod>` : ''}${u.i ? `<image:image><image:loc>${B}${e(u.i)}</image:loc></image:image>` : ''}</url>`).join('\n')}\n</urlset>`);
export const index = () => x(`<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${Object.entries(mapy).map(([n, u]) => `<sitemap><loc>${B}/${n}.xml</loc><lastmod>${u.map((y) => y.m || '').sort().at(-1)}</lastmod></sitemap>`).join('\n')}\n</sitemapindex>`);
export const rss = () => x(`<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel><title>Krátké recenze</title><link>${B}/</link><description>Nezávislé krátké recenze a testy</description><language>cs</language><atom:link href="${B}/feed/" rel="self" type="application/rss+xml"/>${recenze.slice(0, 20).map((r) => `<item><title>${e(r.title)}</title><link>${B}${r.path}</link><guid isPermaLink="false">${B}/?p=${r.id}</guid><pubDate>${new Date(r.date).toUTCString()}</pubDate><description>${e(r.shrnuti || head(r.path).desc || '')}</description></item>`).join('')}</channel></rss>`);
export const llms = () => new Response(`# Krátké recenze\n\n> Český web s recenzemi služeb, e-shopů a elektroniky. Recenze mají skóre z 10, klady a zápory; weby vlastního týmu jsou označené a bez skóre.\n\n- [Jak hodnotíme](${B}/jak-hodnotime/)\n- [O nás](${B}/o-nas/)\n- [Sitemap](${B}/sitemap_index.xml)\n\n## Žebříčky\n${kategorie.filter((k) => idx(k.path) && zebricek(k.id).length > 1).map((k) => `- [${k.name}](${B}${k.path})`).join('\n')}\n\n## Recenze\n${recenze.filter((r) => idx(r.path)).map((r) => `- [${r.nazev}](${B}${r.path})${r.skore ? `: ${String(r.skore).replace('.', ',')}/10. ${r.shrnuti}` : ''}`).join('\n')}\n`, { headers: { 'content-type': 'text/plain; charset=utf-8' } });
