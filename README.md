# kratkerecenze.cz

Static site (Astro 7) on Cloudflare Pages; reader comments run on Pages Functions + D1.

- `src/content/recenze|blog|stranky/*.json` – content (one file = one URL, `path`)
- `src/data/kategorie.json` – categories with guides and FAQ; `redirects.json`, `pretty-links.json` – redirects and affiliate slugs
- `src/data/meta.json` – head data taken over from WordPress; deliberate changes go to `seo-overrides.json`
- `functions/api/[[path]].js` – comments, votes, moderation (`/sprava/`)

`npm run build` → `npm run check` (parity, links, images, sitemaps). `npm run test:api` needs local `wrangler pages dev --port 8791`.
Quick fix deploy: `gh workflow run build.yml -f quick=true`.
