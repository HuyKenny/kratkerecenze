#!/usr/bin/env python3
"""Crawl the live WordPress site once → seed/live-meta.json, the reference for check-dist.mjs (URL + head parity)."""
import json, re, sys, html, time, urllib.request, urllib.error, urllib.parse
from concurrent.futures import ThreadPoolExecutor
B = 'https://kratkerecenze.cz'
class NR(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None
op = urllib.request.build_opener(NR)
UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0 Safari/537.36'}
def fetch(p):
    for i in range(3):
        try:
            r = op.open(urllib.request.Request(B + p, headers=UA), timeout=60); return r.status, dict(r.headers), r.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 502, 503, 504, 522) and i < 2: time.sleep(4); continue
            return e.code, dict(e.headers), b''
        except Exception: time.sleep(2)
    return 0, {}, b''
def one(r, s):
    m = re.search(r, s, re.S | re.I); return html.unescape(re.sub(r'\s+', ' ', m.group(1))).strip() if m else ''
def types(s):
    out = []
    for b in re.findall(r'<script[^>]+application/ld\+json[^>]*>(.*?)</script>', s, re.S):
        try: j = json.loads(b)
        except Exception: continue
        for g in (j.get('@graph', [j]) if isinstance(j, dict) else j):
            t = g.get('@type'); out.append('+'.join(t) if isinstance(t, list) else t)
    return sorted(set(filter(None, out)))
def info(p):
    st, h, b = fetch(p)
    h = {k.lower(): v for k, v in h.items()}
    d = {'status': st}
    if st in (301, 302, 307, 308): d['to'] = h.get('location', ''); return p, d, []
    if st != 200 or 'html' not in h.get('content-type', ''): d['type'] = h.get('content-type', ''); return p, d, []
    s = b.decode('utf-8', 'replace')
    d.update(title=one(r'<title>(.*?)</title>', s), desc=one(r'<meta name="description" content="([^"]*)"', s), robots=one(r'<meta name="robots" content="([^"]*)"', s),
             canonical=one(r'<link rel="canonical" href="([^"]*)"', s), ogimg=one(r'<meta property="og:image" content="([^"]*)"', s),
             h1=re.sub(r'<[^>]+>', '', one(r'<h1[^>]*>(.*?)</h1>', s)).strip(), ld=types(s))
    L = set()
    for u in re.findall(r'<a[^>]+href="([^"#]+)', s):
        u = urllib.parse.urljoin(B + p, html.unescape(u)); q = urllib.parse.urlsplit(u)
        if q.netloc in ('kratkerecenze.cz', 'www.kratkerecenze.cz') and not q.query and not re.search(r'/wp-(admin|content|json|login)|\.(jpe?g|png|webp|gif|pdf)$', q.path): L.add(q.path)
    return p, d, L
seen, queue, res = set(), {'/'}, {}
for sm in re.findall(r'<loc>([^<]+)', fetch('/sitemap_index.xml')[2].decode()):
    body = fetch(urllib.parse.urlsplit(sm).path)[2].decode()
    json.dump(re.findall(r'<loc>([^<]+)</loc>\s*(?:<lastmod>([^<]+))?', body), open('seed/' + sm.rsplit('/', 1)[1] + '.json', 'w'), indent=0)
    queue |= {urllib.parse.urlsplit(u).path for u in re.findall(r'<url>\s*<loc>([^<]+)', body)}
for t in ('posts', 'pages', 'blog', 'categories', 'tags'):
    queue |= {urllib.parse.urlsplit(x['link']).path for x in json.load(open(f'.export/{t}.json'))}
while queue:
    seen |= queue
    with ThreadPoolExecutor(6) as ex: R = list(ex.map(info, sorted(queue)))
    new = set()
    for p, d, L in R: res[p] = d; new |= set(L)
    print(len(res), flush=True); queue = new - seen
json.dump(dict(sorted(res.items())), open('seed/live-meta.json', 'w'), ensure_ascii=False, indent=0)
