#!/usr/bin/env python3
"""IndexNow: submit all sitemap URLs (or paths given as arguments) of the live site. The key file in public/ is public by design."""
import glob, json, os, re, sys, urllib.request
B = 'https://kratkerecenze.cz'; K = os.path.basename(glob.glob('public/' + '[0-9a-f]' * 32 + '.txt')[0])[:-4]
g = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'kr-indexnow/1.0'}), timeout=30).read().decode()
U = [B + p for p in sys.argv[1:]] or [u for m in re.findall(r'<loc>([^<]+)', g(B + '/sitemap_index.xml')) for u in re.findall(r'<loc>([^<]+)', g(m))]
r = urllib.request.Request('https://api.indexnow.org/indexnow', json.dumps({'host': 'kratkerecenze.cz', 'key': K, 'keyLocation': f'{B}/{K}.txt', 'urlList': sorted(set(U))}).encode(), {'content-type': 'application/json'})
print(len(set(U)), urllib.request.urlopen(r, timeout=30).status)
