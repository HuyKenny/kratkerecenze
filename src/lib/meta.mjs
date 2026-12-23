// Head data of every page: snapshot of the live WordPress (src/data/meta.json) + deliberate changes (seo-overrides.json).
// Shared with scripts/check-dist.mjs, so the parity check expects exactly what the templates print.
export const ROK = new Date().getFullYear();
// WordPress composed ranking titles from the current year; keep them rolling. Only for category pages.
export const rocnik = (s) => (s || '').replace(/\b2026\b/g, String(ROK));
export function seo(path, meta, over, kategorie) {
	const m = { ...(meta[path] || {}), ...(over[path] || {}) };
	return kategorie ? { ...m, title: rocnik(m.title), desc: rocnik(m.desc), h1: rocnik(m.h1) } : m;
}
