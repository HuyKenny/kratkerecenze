/** Finds the review a dead address most likely meant. Self-contained: the 404 page inlines it with toString().
 * index = [[path, title, gambling 0|1]]; returns { jdi: path of a certain match or '', tipy: [index rows] } */
export function nejblizsi(path, index) {
	const STOP = new Set('recenze recenzi recenzia review reviews zkusenosti nazory test cz com sk eu net www html php a na se v ve s z do od pro je to jak co kde vse o index blog category tag page amp go img komplexni podrobna nejlepsi velka online'.split(' '));
	const slova = (t) => { try { t = decodeURIComponent(t); } catch { /* broken escape */ } return t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().split(/[^a-z0-9]+/).filter((x) => x.length > 1 && !STOP.has(x) && !/^\d{1,2}$/.test(x)); };
	const Q = [...new Set(slova(path))]; if (!Q.length) return { jdi: '', tipy: [] };
	const I = index.map((r) => ({ r, s: slova(r[0]) })), cetnost = new Map();
	for (const { s } of I) for (const x of new Set(s)) cetnost.set(x, (cetnost.get(x) || 0) + 1);
	const shoda = (q, s) => { let m = 0; for (const x of s) { if (x === q) return 1; if (q.length > 3 && x.length > 3 && (x.startsWith(q) || q.startsWith(x))) m = 0.7; } return m; };
	const vaha = (q) => 1 / (cetnost.get(q) || 1);
	const V = I.map(({ r, s }) => ({ r, s, b: Q.reduce((n, q) => { const m = shoda(q, s); return n + m * (0.2 + vaha(q)); }, 0) })).filter((x) => x.b > 0.25).sort((a, b) => b.b - a.b || a.s.length - b.s.length);
	// certain = the brand (first word) is the same, it is rare across the site and no other review scores the same
	const [a, b] = V, jiste = a && a.s[0] === Q[0] && cetnost.get(Q[0]) <= 3 && Q[0].length > 2 && (!b || a.b > b.b + 0.01 || b.s[0] !== Q[0] || a.s.length < b.s.length);
	return { jdi: jiste ? a.r[0] : '', tipy: V.filter((x) => !x.r[2]).slice(0, 6).map((x) => x.r) };
}
