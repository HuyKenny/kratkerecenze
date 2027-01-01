#!/usr/bin/env python3
"""Applies a re-check of reviews: python3 scripts/aktualizuj.py spec.json
spec = {slug: {uvod: html (replaces everything before the first table or h2), nahrad: [[old, new], ...] (all text fields, must match), vloz: {h2 id: html put before it, or "konec"}, smaz: [h2 id, ...], nadpisy: {h2 id: new text}, regex: [[pattern, replacement]] (body only), html: whole new body, kriteria: {name: [value, reason, source]}, skore, odkaz,
 shrnuti, klady, zapory, title, faq: [[q, a]], zdroje: [[label, url]], porovnani: [slug], overeno: date, zdroj, cover: {src, alt}, seo: {title, desc, h1}}}
With kriteria the score is computed again; new pictures in the body are registered in obrazky.json."""
import json, re, sys
from datetime import datetime, timezone
from pathlib import Path
src = Path('scripts/novy-clanek.py').read_text().split("if __name__ == '__main__':")[0]; N = {'__name__': 'nc'}; exec(compile(src, 'nc', 'exec'), N)
OV = 'src/data/seo-overrides.json'; over = json.load(open(OV)); now = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
nb = lambda t: t.replace(r'\ ', ' ').replace(' ', '[ \xa0]'); hotovo = {}
sys.path.insert(0, str(Path.home() / 'ai/scripts/kratkerecenze')); from skore import celkove, KRITERIA; OB = 'src/data/obrazky.json'; obr = json.load(open(OB)); fi = N['fi'] if 'fi' in N else None
def pevne(x):  # no line breaks inside numbers, prices and dates
    if isinstance(x, list): return [pevne(y) for y in x]
    return re.sub(r'(?<=\d) (?=\d{3}(?!\d)|Kč|€|%|eur|dn|let|hodin|měsíc)|(?<=\d\.) (?=\d)', '\xa0', x)
for slug, s in json.load(open(sys.argv[1])).items():
    f = f'src/content/recenze/{slug}.json'; r = json.load(open(f)); b = r['body']
    if s.get('html'):  # whole new text; {{OBR n}} keeps the n-th picture or video of the old one
        O = re.findall(r'<figure>\s*<(?:img|iframe).*?</figure>|<img [^>]*>|<iframe.*?</iframe>', b, re.S); b = re.sub(r'\{\{OBR (\d+)\}\}', lambda m: (lambda o: o if o.startswith('<figure') else f'<p>{o}</p>')(O[int(m[1])]), s['html'])
    for k in r['kriteria']:
        if k['nazev'] in s.get('kriteria', {}): k['hodnota'], k['zduvodneni'], k['zdroj'] = s['kriteria'][k['nazev']]
    for a, c in s.get('regex', []):
        b, n = re.subn(nb(a), c, b, flags=re.S); assert n, (slug, 'regex', a)
    for a, c in s.get('nahrad', []):
        X = re.compile(nb(re.escape(a))); n = 0
        def z(t):
            global n
            t, k = X.subn(lambda m: c, t); n += k; return t
        b = z(b); r['shrnuti'] = z(r['shrnuti'])
        for k in ('klady', 'zapory'): r[k] = [z(x) for x in r[k]]
        for k in r['kriteria']: k['zduvodneni'] = z(k['zduvodneni']); k['zdroj'] = z(k['zdroj'])
        assert n, (slug, 'not found', a)
    for h, t in s.get('nadpisy', {}).items(): b, n = re.subn(rf'(<h2 id="{h}"[^>]*>).*?</h2>', lambda m: m[1] + t + '</h2>', b, flags=re.S); assert n == 1, (slug, h)
    if s.get('uvod'):
        i = min(x for x in (b.find('<figure class="tabulka"'), b.find('<div class="tabulka"'), b.find('<h2'), b.find('<figure')) if x >= 0); b = s['uvod'] + '\n' + b[i:]
    for h in s.get('smaz', []): b, n = re.subn(rf'<h2 id="{h}".*?(?=<h2|\Z)', '', b, flags=re.S); assert n == 1, (slug, h)
    for h, x in s.get('vloz', {}).items():
        if h == 'konec': b += '\n' + x; continue
        assert b.count(f'<h2 id="{h}"') == 1, (slug, h); b = b.replace(f'<h2 id="{h}"', x + f'\n<h2 id="{h}"')
    for h in re.findall(r'<h2>(.*?)</h2>', b): b = b.replace(f'<h2>{h}</h2>', f'<h2 id="{N["slug"](re.sub("<[^>]+>", "", h))}">{h}</h2>')
    r['body'] = b; r['toc'] = [[i, re.sub(r'<[^>]+>', '', t).strip()] for i, t in re.findall(r'<h2 id="([^"]+)"[^>]*>(.*?)</h2>', b, re.S)]
    for k in ('shrnuti', 'klady', 'zapory', 'title', 'faq', 'zdroje', 'porovnani', 'overeno', 'zdroj', 'odkaz', 'skore', 'nase'):
        if k in s: r[k] = s[k]
    if r.get('nase'): r['skore'] = None; r['kriteria'] = []  # our own site: no score
    kryt = [s['cover']['src']] if s.get('cover') else []
    for u in kryt + re.findall(r'<img[^>]+src="(/wp-content/[^"]+)', b):
        if u not in obr: _, obr[u] = fi['var'](u); assert 'err' not in obr[u], u
    if kryt: r['cover'] = {**s['cover'], 'w': obr[kryt[0]]['w'], 'h': obr[kryt[0]]['h']}
    if s.get('kriteria') and 'skore' not in s and r['skore'] is not None:
        NK = {n: k for k, n in KRITERIA}; old = r['skore']; r['skore'], d = celkove({NK[k['nazev']]: k['hodnota'] for k in r['kriteria']}, len(r['zapory']), fakta_text=re.sub('<[^>]+>', ' ', b)); print('  score', old, '→', r['skore'], d)
    r.update({k: pevne(r[k]) for k in ('body', 'shrnuti', 'klady', 'zapory', 'faq', 'title') if k in r}); r['modified'] = r['modified'] if s.get('bez_data') else now; over.setdefault(r['path'], {}).update(s.get('seo', {})); hotovo[f] = r
    print(slug, len(re.sub(r'<[^>]+>', ' ', b).split()), 'words')
for f, r in hotovo.items(): json.dump(r, open(f, 'w'), ensure_ascii=False, indent=1)  # all or nothing
json.dump(over, open(OV, 'w'), ensure_ascii=False, indent=1)
raw = open(OB).read(300); m = re.match(r'[\[{]\n( *)\S', raw); json.dump(obr, open(OB, 'w'), ensure_ascii=False, **({'indent': len(m[1])} if m else {}))
