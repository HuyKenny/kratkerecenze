#!/usr/bin/env python3
"""Adds or updates an article in the repo: python3 scripts/novy-clanek.py spec.json
spec = list of {id, slug, title, nazev, cats, cover: {src, alt}, seo: {title, desc}, html, date?} and for a review also
kriteria: [[name, value, reason, source] x5] (score is computed), shrnuti, klady, zapory, odkaz, faq, zdroje, porovnani, overeno. The cover file must already be in public/wp-content/uploads.
Writes the content file, meta.json, posts-index.json, obrazky.json and WebP variants. Then: vnitrni-odkazy.py, alty.py, build, check."""
import json, re, sys, unicodedata
from datetime import datetime, timedelta, timezone
from bs4 import BeautifulSoup, Comment
src = open('scripts/fetch-images.py').read().replace("IM = json.load(open('.export/images.json'))", 'IM = {}')
fi = {'__name__': 'fi'}; exec(compile(src, 'fetch-images.py', 'exec'), fi)
B = 'https://kratkerecenze.cz'
slug = lambda t: re.sub(r'[^a-z0-9]+', '-', unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()).strip('-')[:60]
def telo(raw):
    d = BeautifulSoup(raw, 'lxml'); r = d.body; toc = []; used = set()
    for c in r.find_all(string=lambda t: isinstance(t, Comment)): c.extract()
    for a in r.find_all('a', href=True):
        if a['href'].startswith(B): a['href'] = a['href'][len(B):] or '/'
        if a['href'].startswith('http'): a['rel'] = 'nofollow noopener' if 'nofollow' in (a.get('rel') or []) else 'noopener'; a['target'] = '_blank'
    for t in r.find_all('table'): t.attrs = {}; (t.parent.unwrap() if t.parent.name == 'figure' else None); t.wrap(d.new_tag('div', attrs={'class': 'tabulka'}))
    for h in r.find_all('h2'):
        i = b = slug(h.get_text()) or 'cast'; k = 2
        while i in used: i = f'{b}-{k}'; k += 1
        used.add(i); h.attrs = {'id': i}; toc.append([i, h.get_text(' ', strip=True)])
    return re.sub(r'\n{2,}', '\n', r.decode_contents()).strip(), toc
def pevne(x):  # no line breaks inside numbers, prices and dates
    if isinstance(x, list): return [pevne(y) for y in x]
    return re.sub(r'(?<=\d) (?=\d{3}(?!\d)|Kč|€|%|eur|dn|let|hodin|měsíc)|(?<=\d\.) (?=\d)', '\xa0', x)
def recenze(a):
    if a.get('nase'): return {'skore': None, 'kriteria': [], 'zdroj': 'reserse', 'nase': True, **{k: pevne(a[k]) for k in ('shrnuti', 'klady', 'zapory', 'faq')}, **{k: a[k] for k in ('odkaz', 'zdroje', 'porovnani', 'overeno')}}  # our own site: no score
    import os; sys.path.insert(0, os.path.expanduser('~/ai/scripts/kratkerecenze')); from skore import celkove, KRITERIA
    N = {n: k for k, n in KRITERIA}; K = a['kriteria']; assert [k[0] for k in K] == list(N), 'criteria'
    s, d = celkove({N[k[0]]: k[1] for k in K}, len(a['zapory']), fakta_text=re.sub('<[^>]+>', ' ', a['html'])); print('score', s, d)
    return {'skore': s, 'kriteria': [dict(zip(('nazev', 'hodnota', 'zduvodneni', 'zdroj'), k)) for k in K], 'zdroj': 'reserse', **{k: pevne(a[k]) for k in ('shrnuti', 'klady', 'zapory', 'faq')}, **{k: a[k] for k in ('odkaz', 'zdroje', 'porovnani', 'overeno')}}
L = lambda f: json.load(open(f))
def W(f, o, **k): json.dump(o, open(f, 'w'), ensure_ascii=False, **k)
def odsazeni(f):
    m = re.match(r'[\[{]\n( *)\S', open(f).read(400)); return {'indent': len(m[1])} if m else {}
if __name__ == '__main__':
    F = {n: f'src/data/{n}.json' for n in ('meta', 'posts-index', 'obrazky')}; D = {n: L(f) for n, f in F.items()}
    now = datetime.now(timezone.utc).replace(microsecond=0)
    for n, a in enumerate(L(sys.argv[1])):
        p = f"/{a['slug']}/"; t = a.get('date') or (now - timedelta(minutes=7 * n)).strftime('%Y-%m-%dT%H:%M:%SZ'); body, toc = telo(a['html']); c = a['cover']; R = {}
        if a.get('kriteria') or a.get('nase'): R = recenze(a); body = pevne(body)
        _, o = fi['var'](c['src']); assert 'err' not in o, o; D['obrazky'][c['src']] = o
        f = f"src/content/recenze/{a['slug']}.json"
        W(f, {'id': a['id'], 'path': p, 'title': a['title'], 'date': t, 'modified': t, 'cover': {**c, 'w': o['w'], 'h': o['h']}, 'nazev': a['nazev'], 'cats': a['cats'], 'tags': [], 'skore': None, 'shrnuti': '', 'klady': [], 'zapory': [], 'kriteria': [], 'zdroj': '', 'odkaz': '', 'toc': toc, 'body': body, **R}, indent=1)
        for u in re.findall(r'<img[^>]+src="(/wp-content/[^"]+)', body): _, D['obrazky'][u] = fi['var'](u); assert 'err' not in D['obrazky'][u], u
        vzor = D['meta']['/aplikace-na-anglictinu-srovnani/']
        D['meta'][p] = {'status': 200, 'title': a['seo']['title'], 'desc': a['seo']['desc'], 'robots': vzor['robots'], 'canonical': B + p, 'ogimg': B + c['src'], 'h1': a['title'], 'ld': vzor['ld']}
        D['posts-index'][str(a['id'])] = [p, a['nazev']]; print(p, len(BeautifulSoup(body, 'lxml').get_text().split()), 'words')
    for n, f in F.items(): W(f, D[n], **odsazeni(f))
