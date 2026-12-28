// Head data of every page: snapshot of the live WordPress (src/data/meta.json) + deliberate changes (seo-overrides.json).
// Shared with scripts/check-dist.mjs, so the parity check expects exactly what the templates print.
export const ROK = +(globalThis.process?.env?.ROK || new Date().getFullYear()); // ROK=2027 npm run build = rehearsal of the new year
// WordPress composed ranking titles from the current year; keep them rolling. Only for category pages.
export const rocnik = (s) => (s || '').replace(/\b2026\b/g, String(ROK));
// A review shows the year only when its facts were checked in that year; otherwise the year disappears. Dates such as "9. října 2026" stay.
const rokRecenze = (s, overeno) => (ROK === 2026 ? s : s?.replace(/(?<!\d\.\s\S+)\s2026\b/g, +(overeno || '').slice(0, 4) === ROK ? ` ${ROK}` : ''));
export function seo(path, meta, over, kategorie, overeno) {
	const m = { ...(meta[path] || {}), ...(over[path] || {}) };
	return kategorie ? { ...m, title: rocnik(m.title), desc: rocnik(m.desc), h1: rocnik(m.h1) } : { ...m, title: rokRecenze(m.title, overeno), h1: rokRecenze(m.h1, overeno) };
}
