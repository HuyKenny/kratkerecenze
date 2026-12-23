#!/usr/bin/env python3
"""Live site vs. WordPress snapshot: status, title, canonical, robots, redirects for every known URL (~20 s)."""
import json, re, sys, html, http.client
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import unquote, quote
H = sys.argv[1] if len(sys.argv) > 1 else 'kratkerecenze.cz'; B = 'https://kratkerecenze.cz'
M = json.load(open('src/data/meta.json')); OVER = json.load(open('src/data/seo-overrides.json')); AF = json.load(open('src/data/affil.json'))['nahrady']; [v.update({k: x for k, x in OVER.get(p, {}).items() if k in ('title', 'canonical')}) for p, v in M.items()]
RED = json.load(open('src/data/redirects.json')); un = lambda s: re.sub(r'\s+', ' ', html.unescape(html.unescape(s or ''))).strip()
GONE = re.compile(r'^/(testy/page|blog_category|uncategorized)/|^/tag/(asus|auto|kamera|dasdasd|how-you-feel)/|^/go-')
def get(p):
    c = http.client.HTTPSConnection(H, timeout=20); c.request('GET', quote(p, safe='/?=&%'), headers={'User-Agent': 'Mozilla/5.0 (X11; Linux) kr-check'}); r = c.getresponse(); return r.status, r.headers, r.read().decode('utf-8', 'replace')
def one(i):
    p, v = i
    if p.startswith('/cdn-cgi'): return None
    try: s, h, b = get(p)
    except Exception as e: return p, repr(e)[:60]
    if v['status'] == 200 and not GONE.match(p):
        if s != 200: return p, f'status {s}'
        t = un((re.search(r'<title>(.*?)</title>', b, re.S) or [0, ''])[1]); can = (re.search(r'rel="?canonical"? href="?([^" >]+)', b) or [0, ''])[1]
        if t != un(v['title']): return p, 'title ' + t
        if can != v['canonical']: return p, 'canonical ' + can
        if 'noindex' in (h.get('x-robots-tag') or '') : return p, 'X-Robots-Tag noindex'
        if ('noindex' in v['robots']) != ('noindex' in (re.search(r'name="?robots"? content="([^"]*)', b) or [0, ''])[1]): return p, 'robots'
    elif v['status'] == 200:
        if s not in (301, 302): return p, f'expected redirect, got {s}'
    elif v['status'] < 400 and (s != v['status'] or unquote(h.get('location', '')).replace(B, '') != unquote(AF.get(v['to'], v['to'])).replace(B, '')): return p, f"{s} {h.get('location')}"
with ThreadPoolExecutor(12) as e: R = list(e.map(one, [*M.items(), *[(k, {'status': 200}) if k.startswith('/go-') else (k, {'status': 301, 'to': t}) for k, t in RED.items() if k not in M]]))
bad = [x for x in R if x]; print('checked', len(R), 'bad', len(bad)); [print('  ', *x) for x in bad[:20]]; sys.exit(bool(bad))
