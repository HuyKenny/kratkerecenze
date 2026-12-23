#!/usr/bin/env python3
"""One-off migration step: .export/*.json (raw WP) → clean data in src/content + src/data. Texts are not changed.

Also writes .export/images.json (every upload the new site needs) for scripts/fetch-images.py.
"""
import html, json, os, re, shutil, unicodedata
from urllib.parse import urlsplit, urljoin
from bs4 import BeautifulSoup, Comment

B = 'https://kratkerecenze.cz'
L = lambda n: json.load(open(f'.export/{n}.json', encoding='utf-8'))
posts, pages, blog, cats, tags, media = L('posts'), L('pages'), L('blog'), L('categories'), L('tags'), L('media')
MED = {m['id']: m for m in media}
BYFILE, SIZES = {}, {}
for m in media:
    p = urlsplit(m['source_url']).path; BYFILE[p] = m
    for s in (m.get('media_details') or {}).get('sizes', {}).values():
        if s.get('source_url'): SIZES[urlsplit(s['source_url']).path] = p
images, dead, warn = {}, [], []

def full(u):
    """Any upload URL (also a -768x1024 crop) → path of its original file."""
    q = urlsplit(urljoin(B, html.unescape(u)))
    if q.netloc not in ('kratkerecenze.cz', 'www.kratkerecenze.cz') or '/uploads/' not in q.path: return None
    p = q.path
    if p in SIZES: p = SIZES[p]
    if p not in BYFILE:
        g = re.sub(r'-\d+x\d+(?=\.\w+$)', '', p)
        if g in BYFILE: p = g
    return p

def img_info(p):
    m = BYFILE.get(p); d = (m or {}).get('media_details') or {}
    images.setdefault(p, {'w': d.get('width'), 'h': d.get('height')})
    return images[p]

def txt(s): return html.unescape(re.sub(r'<[^>]+>', '', s or '')).strip()
def slugify(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')[:60]

DROP_ATTR = {'style', 'loading', 'decoding', 'srcset', 'sizes', 'fetchpriority', 'data-start', 'data-end', 'border', 'cellspacing', 'cellpadding', 'data-mce-style'}
KEEP_CLASS = {'kr-hazard', 'kr-hazard__veta', 'kr-hazard__detail', 'promo', 'promo__titulek', 'tlacitko', 'heureka'}
def clean(raw, slug):
    s = BeautifulSoup(raw, 'lxml'); root = s.body or s
    for c in root.find_all(string=lambda t: isinstance(t, Comment)): c.extract()
    for t in root.find_all(['script', 'style', 'noscript']): t.decompose()
    # Heureka widgets → <div class="heureka" data-typ data-pozice data-id>, hydrated by the island in the review template
    for d in root.select('.heureka-affiliate-product, .heureka-affiliate-productselection'):
        n = s.new_tag('div'); n['class'] = 'heureka'
        n['data-typ'] = 'graf' if 'heureka-affiliate-product' in d['class'] else 'nabidky'
        n['data-pozice'] = d.get('data-trixam-positionid', ''); n['data-id'] = d.get('data-trixam-productid') or d.get('data-trixam-productselection') or ''
        d.replace_with(n)
    for d in root.select('.wpsm_promobox'):
        d['class'] = ['promo']
        a = d.select_one('a.wpsm-button')
        if a: d.append(a.extract())
        for t in d.select('.title_promobox'): t.name = 'p'; t['class'] = ['promo__titulek']
    for d in root.select('.wpsm_box'): d['class'] = ['promo']
    for a in root.select('a.wpsm-button, a.btn_offer_block, a.re_track_btn'): a['class'] = ['tlacitko']
    for f in root.find_all('iframe'):
        src = f.get('src') or ''
        if re.search(r'youtube|youtu\.be|vimeo', src):
            src = src.replace('www.youtube.com', 'www.youtube-nocookie.com')
            title = f.get('title') or 'Video'; f.attrs = {'src': src, 'title': title, 'loading': 'lazy', 'allowfullscreen': '', 'class': 'video'}
        elif src: warn.append((slug, 'iframe', src)); f['loading'] = 'lazy'
        else: f.decompose()
    for i in root.find_all('img'):
        p = full(i.get('src') or i.get('data-src') or '')
        if not p: warn.append((slug, 'img', i.get('src'))); continue
        n = img_info(p); alt = i.get('alt', '')
        i.attrs = {'src': p, 'alt': alt}
        if n['w']: i['width'], i['height'] = n['w'], n['h']
    # links to an upload that only open the bigger picture
    for a in root.find_all('a', href=True):
        h = a['href'].strip(); p = full(h)
        if p and a.find('img'): a.unwrap(); continue
        q = urlsplit(urljoin(B + '/', h))
        if q.netloc in ('kratkerecenze.cz', 'www.kratkerecenze.cz'):
            a['href'] = q.path + ('?' + q.query if q.query else '') + ('#' + q.fragment if q.fragment else ''); a.attrs.pop('target', None)
        elif q.scheme in ('http', 'https'):
            rel = set((a.get('rel') if isinstance(a.get('rel'), list) else (a.get('rel') or '').split())); rel.add('noopener'); rel.discard('noreferrer')
            a['rel'] = ' '.join(sorted(rel)); a['target'] = '_blank'
    for t in root.find_all(True):
        for k in list(t.attrs):
            if k in DROP_ATTR or (k.startswith('data-') and 'heureka' not in (t.get('class') or [])): del t.attrs[k]
        if t.name in ('td', 'th', 'table', 'tr', 'figure'):
            for k in ('width', 'height', 'align'): t.attrs.pop(k, None)
        if t.get('class'):
            c = [x for x in (t['class'] if isinstance(t['class'], list) else [t['class']]) if x in KEEP_CLASS or x == 'video']
            if c: t['class'] = c
            else: del t['class']
    for tb in root.find_all('table'):
        par = tb.parent
        if par.name == 'div' and len(par.find_all(True, recursive=False)) == 1: par['class'] = ['tabulka']
        elif par.name == 'figure': par['class'] = ['tabulka']
        else: tb.wrap(s.new_tag('div', attrs={'class': 'tabulka'}))
    for h in root.find_all('h1'): h.name = 'h2'
    for _ in range(3):
        for t in root.find_all(['div', 'span', 'p', 'h2', 'h3', 'h4', 'strong', 'figure']):
            if t.decomposed: continue
            if t.name == 'span' and not t.attrs: t.unwrap(); continue
            if not t.get_text(strip=True) and not t.find(['img', 'iframe', 'table', 'video']) and 'heureka' not in (t.get('class') or []) and not t.select('.heureka'): t.decompose()
    for d in root.find_all('div'):
        if not d.attrs: d.unwrap()
    toc, used = [], set()
    for h in root.find_all('h2'):
        i = h.get('id') or slugify(h.get_text()) or 'cast'; b = i; k = 2
        while i in used: i = f'{b}-{k}'; k += 1
        used.add(i); h['id'] = i; toc.append([i, h.get_text(' ', strip=True)])
    return re.sub(r'\n{2,}', '\n', root.decode_contents()).strip(), toc

lines = lambda s: [x for x in (txt(r) for r in re.split(r'\r?\n', s or '')) if x]
CAT = {c['id']: c for c in cats}
def cover(o):
    m = MED.get(o['featured_media'])
    if not m: return None
    p = urlsplit(m['source_url']).path; i = img_info(p); return {'src': p, 'alt': txt(m.get('alt_text') or ''), 'w': i['w'], 'h': i['h']}
def base(o):
    return {'id': o['id'], 'path': urlsplit(o['link']).path, 'title': txt(o['title']['rendered']), 'date': o['date_gmt'] + 'Z', 'modified': o['modified_gmt'] + 'Z', 'cover': cover(o)}
def nazev(o):
    z = (o['meta'].get('kr_znacka') or '').strip()
    if z: return z
    return txt(o['title']['rendered'])
def write(d, name, o):
    os.makedirs(d, exist_ok=True); json.dump(o, open(f'{d}/{name}.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

for d in ('recenze', 'blog', 'stranky'): shutil.rmtree('src/content/' + d, ignore_errors=True)
for p in posts:
    m = p['meta']; body, toc = clean(p['content']['rendered'], p['slug']); k = m.get('kr_kriteria') or ''
    try: k = json.loads(k) if k.strip() else []
    except ValueError: k = []; warn.append((p['slug'], 'kriteria', 'bad json'))
    write('src/content/recenze', p['slug'], {**base(p), 'nazev': nazev(p), 'cats': p['categories'], 'tags': p['tags'], 'skore': m.get('kr_skore') or None, 'shrnuti': m.get('kr_shrnuti') or '',
        'klady': lines(m.get('kr_pros')), 'zapory': lines(m.get('kr_cons')), 'kriteria': k, 'zdroj': m.get('kr_zdroj_poznani') or '', 'odkaz': (m.get('rehub_offer_product_url') or '').strip(), 'toc': toc, 'body': body})
for typ, src in (('blog', blog), ('stranky', pages)):
    for p in src:
        if p['link'].rstrip('/') == B: continue
        body, toc = clean(p['content']['rendered'], p['slug']); write('src/content/' + typ, p['slug'], {**base(p), 'toc': toc, 'body': body})
def term(c):
    m = c.get('meta') or {}
    f = m.get('kr_faq') or ''
    try: f = json.loads(f) if f.strip() else []
    except ValueError: f = []
    return {'id': c['id'], 'slug': c['slug'], 'name': txt(c['name']), 'path': urlsplit(c['link']).path, 'parent': c.get('parent', 0), 'description': c.get('description', ''),
            'uvod': m.get('kr_uvod') or '', 'pruvodce': m.get('kr_pruvodce') or '', 'zaver': m.get('kr_zaver') or '', 'faq': f}
json.dump([term(c) for c in cats if c['slug'] != 'uncategorized'], open('src/data/kategorie.json', 'w'), ensure_ascii=False, indent=1)
json.dump([{'id': t['id'], 'slug': t['slug'], 'name': txt(t['name']), 'path': urlsplit(t['link']).path, 'count': t['count']} for t in tags], open('src/data/stitky.json', 'w'), ensure_ascii=False, indent=1)
json.dump(images, open('.export/images.json', 'w'))
print('images', len(images), 'warnings', len(warn))
for w in warn[:25]: print(' ', w)
