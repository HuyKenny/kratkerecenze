#!/usr/bin/env python3
"""Fills missing image alts: reviewed thing + nearest heading. Tracking pixels and banners of ad networks keep an empty alt. Run after adding content."""
import glob, html, json, re
n = c = 0
txt = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()
for f in glob.glob('src/content/*/*.json'):
    raw = open(f).read(); r = json.loads(raw); naz = r.get('nazev') or txt(r['title']); seen = {}
    kr = re.sub(r'\s*\(audiokniha\)$', '', naz) if len(naz) <= 60 else re.split(r'[:?–—]', naz)[0].strip()
    if r.get('cover') and not (r['cover'].get('alt') or '').strip(): r['cover']['alt'] = kr; c += 1; seen[kr] = 1
    def sub(m):
        global n
        if m[0].startswith('<h'):
            sub.head = txt(m[0]) or sub.head
            return re.sub(r'<img\b[^>]*>', sub, m[0])
        if re.search(r'alt="[^"]*\w', m[0]) or re.search(r'width="1"|height="1"|imp\.php|src="https?://(?!kratkerecenze)', m[0]): return m[0]
        h = re.sub(r'^\d+[.)]\s*', '', sub.head).rstrip('?:.! ')
        a = kr if not h or h.lower() == kr.lower() else h if kr.lower().split()[0] in h.lower() else f'{kr}: {h[0].lower() + h[1:] if len(h) > 1 and h[1].islower() and h.split()[0] in OBECNE else h}'
        a = a if len(a) <= 110 else a[:110].rsplit(' ', 1)[0]
        seen[a] = seen.get(a, 0) + 1
        if seen[a] > 1: a += f', foto {seen[a]}'
        n += 1; a = html.escape(a, quote=True); t = re.sub(r'\salt="[^"]*"', '', m[0]); return t.replace('<img', f'<img alt="{a}"', 1)
    sub.head = ''
    OBECNE = {'Displej', 'Fotoaparát', 'Výkon', 'Baterie', 'Design', 'Zpracování', 'Balení', 'Obsah', 'Ovládání', 'Cena', 'Závěr', 'Výdrž', 'Zvuk', 'Vzhled', 'Technické', 'Jak', 'Co', 'Kvalita', 'Parametry', 'Specifikace', 'První', 'Úklid', 'Mopování', 'Aplikace', 'Konstrukce'}
    r['body'] = re.sub(r'<h[1-4]\b.*?</h[1-4]>|<img\b[^>]*>', sub, r['body'], flags=re.S)
    if json.loads(raw) != r:
        ind = re.match(r'\{\n( *)', raw); open(f, 'w').write(json.dumps(r, ensure_ascii=False, indent=len(ind[1]) if ind else None) + ('\n' if raw.endswith('\n') else ''))
print('body alts', n, 'covers', c)
