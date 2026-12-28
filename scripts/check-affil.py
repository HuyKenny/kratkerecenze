#!/usr/bin/env python3
"""Opens every partner button of the built site (dist/) once and lists dead campaigns. Run monthly after a build: python3 scripts/check-affil.py
403/429 = the shop blocks robots, the link itself works. <name>.ehub.cz = landing page run for the bank by eHub, fine. Dead = network error page, or the redirect never leaves the network."""
import glob, html, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit
import requests
PL = {x['slug'].strip('/'): x['url'] for x in json.load(open('src/data/pretty-links.json'))}
NAH = json.load(open('src/data/affil.json'))['nahrady']  # ended campaigns, replaced at build time
PL = {k: NAH.get(u, u) for k, u in PL.items()}
H = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/142.0 Safari/537.36', 'Accept-Language': 'cs'}
NET = re.compile(r'(^|\.)(ehub\.cz|go2cloud\.org|affilmaster\.com|affiliateport\.eu|scaletrk\.com|dognet\.(com|sk)|awin1\.com|kqzyfj\.com|tkqlhce\.com|jdoqocy\.com|dpbolvw\.net|anrdoezrs\.net)$')
GO = {}  # /go/<name> → target, as deployed
for l in open('dist/_redirects'):
    a, b, _ = l.split(' ')
    if a.startswith('/go/'): GO[a] = b.strip()
L = {}
for f in glob.glob('dist/**/index.html', recursive=True):
    for t in re.findall(r'<a [^>]*rel="[^"]*sponsored[^>]*>', open(f).read()):
        u = html.unescape(re.search(r'href="([^"]+)"', t)[1])
        if u.startswith('/go/'): u = GO[u]
        elif u.startswith('/'): u = PL.get(u.strip('/'), '')
        if u.startswith('http') and 'heureka.cz' not in u: L.setdefault(u, f[5:-11])
def go(i):
    u, p = i
    try:
        r = requests.get(u, headers=H, timeout=12, stream=True); h = urlsplit(r.url).hostname or ''; b = r.raw.read(4000, decode_content=True).decode('utf-8', 'replace') if NET.search(h) else ''
        if h in ('ehub.cz', 'www.ehub.cz') or NET.search(h) and not h.endswith('.ehub.cz'): return 'DEAD', r.status_code, p, u, re.sub(r'<[^>]+>|\s+', ' ', b)[:60]
        if r.status_code in (404, 410) or r.status_code >= 500: return 'DEAD', r.status_code, p, u, r.url[:80]
        return 'ok', r.status_code, p, u, h
    except requests.RequestException as e: return 'DEAD', type(e).__name__, p, u, ''
with ThreadPoolExecutor(12) as e: R = list(e.map(go, L.items()))
dead = [x for x in R if x[0] == 'DEAD']
print('partner links', len(R), 'dead', len(dead)); [print('  ', *x[1:]) for x in dead]; sys.exit(bool(dead))
