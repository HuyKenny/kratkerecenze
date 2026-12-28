// public/_redirects + public/_headers (prebuild). Order matters: first matching rule wins on Cloudflare Pages.
import { readFileSync, writeFileSync } from 'node:fs';
import { affiliate, cilPartnera } from '../src/lib/affil.mjs';
const J = (f) => JSON.parse(readFileSync(f, 'utf8'));
const R = [], seen = new Set();
const add = (a, b, c) => { if (!seen.has(a)) { seen.add(a); R.push(`${a} ${b} ${c}`); } };
for (const l of J('src/data/pretty-links.json')) { const s = '/' + l.slug.replace(/^\/|\/$/g, ''); const u = affiliate(l.url); add(s, u, l.code); add(s + '/', u, l.code); }
for (const [a, b] of Object.entries(J('src/data/redirects.json'))) { const c = b.startsWith('http') ? 302 : 301, u = b.startsWith('http') ? affiliate(b) : b; add(a, u, c); if (a.endsWith('/')) add(a.slice(0, -1), u, c); }
for (const [n, { u }] of Object.entries(J('src/data/go.json'))) { const c = cilPartnera(u); if (!c) throw new Error('go link without target: ' + n); add('/go/' + n, c, 302); add(`/go/${n}/`, c, 302); }
for (const [p, v] of Object.entries(J('seed/live-meta.json'))) if (v.status === 301) add(p, v.to.replace('https://kratkerecenze.cz', ''), 301);
// splats last
for (const [a, b] of [['/testy/page/*', '/testy/'], ['/blog_category/*', '/blog/'], ['/blog/page/*', '/blog/'], ['/page/*', '/kategorie/'], ['/:a/page/*', '/:a/'], ['/:a/:b/page/*', '/:a/:b/'], ['/:a/:b/:c/page/*', '/:a/:b/:c/'], ['/category/*', '/:splat'], ['/author/*', '/o-nas/'], ['/uncategorized/*', '/kategorie/'], ['/comments/feed/*', '/feed/'], ['/sitemap.xml', '/sitemap_index.xml'], ['/wp-sitemap.xml', '/sitemap_index.xml'], ['/post-sitemap.xml', '/post-sitemap1.xml'], ['/wp-login.php', '/'], ['/wp-admin/*', '/'], ['/add-review/*', '/']]) add(a, b, 301);
add('/feed/', '/feed.xml', 200); add('/feed', '/feed.xml', 200);
const bad = R.filter((r) => r.length > 1000); if (bad.length || R.length > 1900) throw new Error('redirect limits: ' + R.length + ' ' + bad);
writeFileSync('public/_redirects', R.join('\n') + '\n');
writeFileSync('public/_headers', `/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  Referrer-Policy: strict-origin-when-cross-origin
  Strict-Transport-Security: max-age=31536000
  Permissions-Policy: camera=(), microphone=(), geolocation=()
/_astro/*
  Cache-Control: public, max-age=31536000, immutable
/img/*
  Cache-Control: public, max-age=2592000
/wp-content/uploads/*
  Cache-Control: public, max-age=2592000
/feed.xml
  Content-Type: application/rss+xml; charset=utf-8
/go/*
  X-Robots-Tag: noindex, nofollow
/sprava/*
  X-Robots-Tag: noindex, nofollow
https://:project.pages.dev/*
  X-Robots-Tag: noindex
https://:version.:project.pages.dev/*
  X-Robots-Tag: noindex
`);
console.log('redirects', R.length);
