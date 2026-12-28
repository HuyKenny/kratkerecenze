#!/usr/bin/env python3
"""Brand logos for the rankings → public/img/loga/<slug>.webp + src/data/loga.json {review slug: [file, w, h]}.
1) kuponmat.cz store library by brand name, 2) the brand's own site icon (apple-touch-icon / 192px icon). No logo → text tag in the template.
Existing files are kept (use --force). Products (electronics) show their photo instead."""
import glob, importlib.util, io, json, os, re, sys, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import requests
from PIL import Image
import socket; _dns = socket.getaddrinfo
s = importlib.util.spec_from_file_location('sl', '/home/kenny/ai/scripts/portfolio/shop-logos.py'); sl = importlib.util.module_from_spec(s); s.loader.exec_module(sl)
socket.getaddrinfo = _dns  # sl pins kuponmat.cz to the origin server (expired certificate there) — go through Cloudflare as everyone else
H = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/142.0 Safari/537.36'}
DOM = {'Lidl e-shop': 'lidl.cz', 'Lelosi': 'lelosi.cz', 'Vivaco': 'vivaco.cz', 'Sanitino': 'sanitino.cz', 'Manufaktura': 'manufaktura.cz', 'Bezvasport': 'bezvasport.cz', 'iPrice': 'iprice.cz', 'Puella': 'puellavune.cz', 'VýprodejPovlečení': 'vyprodejpovleceni.cz', 'JabkoLevně': 'jabkolevne.cz', 'Martinus': 'martinus.cz', 'Patria Finance': 'finance.patria.cz', 'PODA': 'poda.cz', 'Slavia pojišťovna': 'slavia-pojistovna.cz', 'Mobilegear': 'mobilegear.cz', 'Honzovy longboardy': 'honzovy-longboardy.cz', 'Zlatoproradost': 'zlatoproradost.cz', 'TUI': 'tui.cz', 'Lepší.TV': 'xn--lep-tma39c.tv', 'Čedok': 'cedok.cz', 'Direct pojišťovna': 'direct.cz', 'Breuninger': 'breuninger.com', 'Brasty': 'brasty.cz', 'AXA Assistance': 'axa-assistance.cz', 'Fielmann': 'fielmann.cz', 'Atis': 'atis.cz', 'Sparkys': 'sparkys.cz', 'PuzzleYou': 'puzzleyou.cz', 'AliExpress': 'aliexpress.com', 'Pompo': 'pompo.cz', 'Glami': 'glami.cz', 'Lentiamo': 'lentiamo.cz', 'Apple Music':'music.apple.com','Panda Dome VPN':'pandasecurity.com','Tinder':'tinder.com','GamsGo':'gamsgo.com','NordVPN':'nordvpn.com','Stálý nájem':'stalynajem.cz','Rich Meet Beautiful':'richmeetbeautiful.com','eDarling':'edarling.cz','Oneplay':'oneplay.cz','HBO Max':'hbomax.com','Be2':'be2.cz','Proton VPN':'protonvpn.com','PrivateVPN':'privatevpn.com','Unlocator':'unlocator.com','Badoo':'badoo.com','Surfshark':'surfshark.com','Carvago':'carvago.com','WiTopia':'witopia.com','Prima+':'iprima.cz','Academic Singles':'academicsingles.cz','Ideální nájemce':'idealninajemce.cz','Victoria Milan':'victoriamilan.com','Elite Date':'elitedate.cz','VeePN':'veepn.com','Vodafone':'vodafone.cz','Yellobar':'yellobar.cz',
'HypoSpace':'hypospace.cz','Portu':'portu.cz','Raiffeisenbank':'rb.cz','XTB':'xtb.com','RazDvaPůjčka':'razdvapujcka.cz','Hyponamíru':'hyponamiru.cz','Cofidis':'cofidis.cz','Via SMS':'viasms.cz','Hypotéka České spořitelny':'csas.cz','mBank':'mbank.cz','Ferratum Credit':'ferratum.cz','ExpressCash':'expresscash.cz','Air Bank':'airbank.cz','Movinero':'movinero.cz','Fondee':'fondee.cz','Mutumutu':'mutumutu.cz','Home Credit':'homecredit.cz','Creditea':'creditea.cz','Tipsport':'tipsport.cz','Apollo Games':'apollogames.cz','Investown':'investown.cz','VistaCredit':'vistacredit.cz','Degiro':'degiro.cz','Portu Gallery':'portugallery.cz','Zonky':'zonky.cz','Sazka (Allwyn)':'sazka.cz','Půjčka Plus':'pujckaplus.cz','Flexifin':'flexifin.cz','Binance':'binance.com','MerkurXtip':'merkurxtip.cz','Betano':'betano.cz','ZaploNaSplátky':'zaplo.cz','Česká spořitelna':'csas.cz','Plná peněženka':'plnapenezenka.cz','CoolCredit':'coolcredit.cz','SOSCredit':'soscredit.cz','Star Casino':'starcasino.cz','GrandWin':'grandwin.cz','Revolut':'revolut.com','ProfiCredit':'proficredit.cz','CreditOn':'crediton.cz','Fingood':'fingood.cz','Zaplo':'zaplo.cz','Provident':'provident.cz','Fortuna':'ifortuna.cz','Twisto':'twisto.cz','Tokyo Casino':'tokyo.cz','LuckyBet':'luckybet.cz','Bit.plus':'bit.plus','Trading 212':'trading212.com','CreditGo':'creditgo.cz',
'Sellpy':'sellpy.cz','vidaXL':'vidaxl.cz','Temu':'temu.com','Joom':'joom.com','Od Karla':'odkarla.cz','Sinsay':'sinsay.com','Alori':'alori.cz','Zalando':'zalando.cz','JYSK':'jysk.cz','About You':'aboutyou.cz','Krytoland':'krytoland.cz','Libristo':'libristo.cz','Wolt':'wolt.com','Swappie':'swappie.com','Easylingo':'easylingo.com','Raid: Shadow Legends':'raidshadowlegends.com','Travian Legends':'travian.com','Elvenar':'elvenar.com','World of Tanks':'worldoftanks.eu','Farmerama':'farmerama.com','Enlisted':'enlisted.net','War Thunder':'warthunder.com','World of Warships':'worldofwarships.eu','Star Conflict':'star-conflict.com','Divoké kmeny':'divokekmeny.cz','Grepolis':'grepolis.com','Forge of Empires':'forgeofempires.com','Crossout':'crossout.net','CRSED: F.O.A.D.':'crsed.net','War Robots':'warrobots.com','Upgates':'upgates.cz','Happy Caps':'happycaps.cz',
'Aukro':'aukro.cz','Knihy Dobrovský':'knihydobrovsky.cz','Kamali':'kamali.cz','Openfactor':'openfactor.cz','CreditPortal':'creditportal.cz','ACEMA':'acema.cz','eToro':'etoro.com','Chance':'chance.cz'}
fold = lambda x: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', re.sub(r'\.(cz|com|net|eu|sk|to|plus)$', '', x.strip().lower())).encode('ascii', 'ignore').decode())
STORES = {}
for x in sl.stores(): STORES.setdefault(fold(x['name']), x)
def save(im, slug):
    im = im.convert('RGBA'); bb = im.getchannel('A').getbbox(); im = im.crop(bb) if bb else im
    im.thumbnail((200, 96), Image.LANCZOS); os.makedirs('public/img/loga', exist_ok=True); f = f'public/img/loga/{slug}.webp'; im.save(f, 'WEBP', quality=88); return [f[6:], *im.size]
def icon(d):
    best = None
    try:
        r = requests.get('https://' + d, headers=H, timeout=12); h = r.text; c = []
        for t in re.findall(r'<link[^>]+>', h):
            if not re.search(r'rel=["\'][^"\']*icon', t): continue
            u = re.search(r'href=["\']([^"\']+)', t); z = re.search(r'sizes=["\'](\d+)', t)
            if u: c.append((180 if 'apple' in t else int(z.group(1)) if z else 16, urllib.parse.urljoin(r.url, u.group(1).replace('&amp;', '&'))))
        c += [(100, urllib.parse.urljoin(r.url, '/apple-touch-icon.png'))]
        for _, u in sorted(c, reverse=True)[:4]:
            if u.endswith('.svg'): continue
            try:
                im = Image.open(io.BytesIO(requests.get(u, headers=H, timeout=10).content))
                if im.width >= 64: return im
            except Exception: pass
    except Exception: pass
    try:
        im = Image.open(io.BytesIO(requests.get(f'https://www.google.com/s2/favicons?domain={d}&sz=128', headers=H, timeout=10).content))
        return im if im.width >= 48 else None
    except Exception: return None
def one(f):
    r = json.load(open(f)); slug = os.path.basename(f)[:-5]; n = r['nazev']; o = f'public/img/loga/{slug}.webp'
    if os.path.exists(o) and '--force' not in sys.argv: return slug, ['/img/loga/%s.webp' % slug, *Image.open(o).size], 'mam'
    if set(r['cats']) & EL or 'audiokniha' in n: return slug, None, 'produkt'
    st = STORES.get(fold(n)); lid = ((st or {}).get('meta') or {}).get('store_image')
    if lid:
        try:
            m = requests.get(f'{sl.BASE}/media/{lid}', headers=H, timeout=30).json(); return slug, save(Image.open(io.BytesIO(requests.get(m['source_url'], headers=H, timeout=30).content)), slug), 'kuponmat'
        except Exception as ex: print('kuponmat', n, repr(ex)[:120])
    d = DOM.get(n) or (unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().lower() if re.fullmatch(r'\S+\.(cz|com|net|to)', n) else None)
    im = icon(d) if d else None
    return slug, save(im, slug) if im else None, 'ikona' if im else 'NIC ' + n
C = json.load(open('src/data/kategorie.json')); EL = {c['id'] for c in C if c['path'].startswith('/elektronika/')}
with ThreadPoolExecutor(8) as ex: R = list(ex.map(one, sorted(glob.glob('src/content/recenze/*.json'))))
json.dump({a: b for a, b, _ in R if b}, open('src/data/loga.json', 'w'), indent=0)
import collections; print(collections.Counter(x[2].split(' ')[0] for x in R)); print([x[2][4:] for x in R if x[2].startswith('NIC')])
F = [(a, b) for a, b, _ in R if b]; W = 10; S = Image.new('RGB', (W * 130, (len(F) // W + 1) * 70), 'white')
for i, (a, b) in enumerate(F):
    im = Image.open('public' + b[0]).convert('RGBA'); im.thumbnail((110, 56)); S.paste(im, (i % W * 130 + 8, i // W * 70 + 6), im)
S.save('/tmp/claude-1000/s/346050046219/scratchpad/loga.png')
