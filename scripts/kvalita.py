#!/usr/bin/env python3
"""Which reviews meet the current standard: python3 scripts/kvalita.py [gsc.json] [--vse]
Standard: re-checked (overeno), table, 4+ questions, sources, 2+ pictures in the text, comparison. Prints the missing parts, ordered by impressions."""
import glob, json, re, sys
G = next((a for a in sys.argv[1:] if a.endswith('.json')), None) or sorted(glob.glob('/home/kenny/ai/reports/kratkerecenze/gsc-*.json'))[-1]
P = {x['keys'][0].split('.cz', 1)[1]: x for x in json.load(open(G))['pages_90d']}; M = json.load(open('src/data/meta.json')); V = []
for f in glob.glob('src/content/recenze/*.json'):
    r = json.load(open(f)); b = r['body']
    if 'noindex' in M[r['path']]['robots'] or not r['kriteria']: continue
    N = [n for n, ok in (('ověření', r.get('overeno')), ('tabulka', '<table' in b), ('otázky', len(r.get('faq') or []) >= 4), ('zdroje', r.get('zdroje')), ('obrázky', len(re.findall('<img', b)) >= 2), ('srovnání', r.get('porovnani'))) if not ok]
    if r['zdroj'] == 'test': N.append('označeno jako test')
    x = P.get(r['path'], {}); V.append((-x.get('impressions', 0), round(x.get('position', 0), 1), r['path'], N))
V.sort(); print(f'{len(V)} reviews, {sum(not v[3] for v in V)} meet the standard, {sum("ověření" not in v[3] for v in V)} re-checked')
for i, p, u, N in V[:None if '--vse' in sys.argv else 40]:
    if N: print(f'{-i:5} {p:5} {u[:60]:60} {", ".join(N)}')
