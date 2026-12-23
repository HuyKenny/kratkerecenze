#!/usr/bin/env python3
"""Read-only export of kratkerecenze.cz WordPress content into .export/ (gitignored raw data).

Comments are NOT exported here: they hold e-mails and go straight to D1 (scripts/import-comments.py).
"""
import base64, json, os, re, sys, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor

CREDS = os.path.expanduser('~/ai/credentials/.kratkerecenze-credentials.env')
OUT = '.export'

def env():
    e = {}
    for r in open(CREDS, encoding='utf-8'):
        r = r.strip()
        if '=' in r and not r.startswith('#'):
            k, v = r.split('=', 1); e[k.replace('export ', '').strip()] = v.strip().strip('"\'')
    return e

E = env(); BASE = E['WP_URL'].rstrip('/')
AUTH = 'Basic ' + base64.b64encode(f"{E['WP_USER']}:{E['WP_APP_PASSWORD']}".encode()).decode()

def get(path, **q):
    u = f'{BASE}/wp-json/{path}?' + urllib.parse.urlencode(q)
    for i in range(4):
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers={'Authorization': AUTH, 'User-Agent': 'kr-export/1.0'}), timeout=90)
            return json.load(r), r.headers
        except Exception as ex:
            if i == 3: raise
def vse(typ, per=20, **q):
    d, h = get('wp/v2/' + typ, per_page=per, page=1, **q)
    n = int(h.get('X-WP-TotalPages') or 1)
    with ThreadPoolExecutor(3) as p:
        for x in p.map(lambda i: get('wp/v2/' + typ, per_page=per, page=i, **q)[0], range(2, n + 1)): d += x
    return d

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for typ, q in {'posts': dict(context='edit', status='publish'), 'pages': dict(context='edit', status='publish'), 'blog': dict(context='edit', status='publish'),
                   'categories': dict(context='edit', per=100), 'tags': dict(context='edit', per=100), 'media': dict(per=100), 'menus': {}, 'menu-items': dict(per=100)}.items():
        try:
            d = vse(typ, **q)
        except Exception as ex:
            print(typ, 'FAILED', ex); continue
        json.dump(d, open(f'{OUT}/{typ}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print(typ, len(d))
