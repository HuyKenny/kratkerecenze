#!/usr/bin/env python3
"""Brand logos → public/img/loga/<slug>.webp + src/data/loga.json {review slug: [file, w, h]}.
A logo is drawn up to 54 CSS px wide, so a 3x phone needs 162 px: every source is collected and the sharpest one wins (never enlarged):
SVG icon → manifest icon → apple-touch-icon → larger favicons → kuponmat.cz library → Google favicon (128 px and more only).
Existing files stay when they are sharp (MIN) – `--force` retries all, `--jen slug,slug` only some, `--sucho DIR` writes to DIR instead of the site.
A hand-picked source goes to RUCNE. Below LIMIT no logo is saved: the template shows the first letter. check-dist guards the size."""
import glob, importlib.util, io, json, os, re, subprocess, sys, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import requests
from PIL import Image
import socket; _dns = socket.getaddrinfo
s = importlib.util.spec_from_file_location('sl', '/home/kenny/ai/scripts/portfolio/shop-logos.py'); sl = importlib.util.module_from_spec(s); s.loader.exec_module(sl)
socket.getaddrinfo = _dns  # sl pins kuponmat.cz to the origin server (expired certificate there) — go through Cloudflare as everyone else
H = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/142.0 Safari/537.36', 'Accept-Language': 'cs'}
BOX, MIN, LIMIT = (320, 192), 162, 108
DOM = {'QRFlowy': 'qrflowy.com', 'Pokector': 'pokector.com', 'NajdiHosting.cz': 'najdihosting.cz', 'Přáničky.cz': 'pranicky.cz', 'Zvířátkům.cz': 'zviratkum.cz', 'Auty.cz': 'auty.cz', 'Hračkárium': 'hrackarium.cz', 'Sporteka.cz': 'sporteka.cz', 'JakýInternet.cz': 'jakyinternet.cz', 'KoupímNic': 'koupimnic.cz', 'Zlevnilo.cz': 'zlevnilo.cz', 'Zaletět.cz': 'zaletet.cz', 'SložPC': 'slozpc.cz', 'DámeNic': 'damenic.cz', 'Expirované.cz': 'expirovane.cz', 'Úvěrko.cz': 'uverko.cz', 'Vteřinka.cz': 'vterinka.cz', 'Vian.cz': 'vian.cz', 'Sbalit.cz': 'sbalit.cz', 'Alkoholický.cz': 'alkoholicky.cz', 'Kuponmat.cz': 'kuponmat.cz', 'Kouzelný děda': 'kouzelnydeda.cz', 'TestJazyka.cz': 'testjazyka.cz', 'Repasovanyiphone.cz': 'repasovanyiphone.cz', 'Museum of Bricks': 'museumofbricks.cz', 'Zavařovacísklo.cz': 'zavarovacisklo.cz', 'Springos.cz': 'springos.cz', 'Relaxworld.cz': 'relaxworld.cz', 'Fjallraven-shop.cz': 'fjallraven-shop.cz', 'Olpran': 'olpran.cz', 'SEVT': 'sevt.cz', 'Keramikaeshop.cz': 'keramikaeshop.cz', 'Knihy.cz': 'knihy.cz', 'Barefootboty.cz': 'barefootboty.cz', 'Swix.cz': 'swix.cz', 'Kreativní svět': 'kreativnisvet.cz', 'Kabelka.cz': 'kabelka.cz', 'Ministerstvo hraček': 'ministerstvohracek.cz', 'ManuTea': 'manutea.cz', 'Merinoobchod.cz': 'merinoobchod.cz', 'Nanospace': 'nanospace.cz', 'WikyHračky': 'wikyhracky.cz', 'T-LED': 't-led.cz', 'Mikov': 'mikov.cz', 'Little Shoes': 'littleshoes.cz', 'Cubenest': 'cubenest.cz', 'OutdoorMarket': 'outdoormarket.cz', 'TLAMA games': 'tlamagames.com', 'DronPro': 'dronpro.cz', 'Leifheit': 'leifheit-online.cz', 'Bagmaster': 'bagmaster.cz', 'Vermont': 'vermont.cz', 'Triola': 'triola.cz', 'Armyshop': 'armyshop.cz', 'Swissten': 'swissten.eu', 'JBL.cz': 'jbl.cz', 'Mamido': 'mamido.cz', 'Iron Aesthetics': 'ironaesthetics.cz', 'Bagalio': 'bagalio.cz', 'Officeo': 'officeo.cz', 'Evona': 'evona.cz', 'Ponožkožrout': 'ponozkozrout.cz', 'LAMAX': 'lamax-electronics.com', 'Kärcher': 'karcher.com', 'Grada': 'grada.cz', 'CCC': 'ccc.eu', 'SCANquilt': 'scanquilt.cz', 'Potten & Pannen': 'pottenpannen.cz', 'Husky': 'huskycz.cz', 'Drátek.cz': 'dratek.cz', 'Concept': 'concept.cz', 'Rossmann': 'rossmann.cz', 'Bambule': 'bambule.cz', 'Bushman': 'bushman.cz', '4camping': '4camping.cz', 'Lékárna.cz': 'lekarna.cz', 'decoDoma': 'decodoma.cz', 'Eppi': 'eppi.cz', 'Kosmas.cz': 'kosmas.cz', 'Šperky.cz': 'sperky.cz', 'Zaminutu.cz': 'zaminutu.cz', '4kids.cz': '4kids.cz', 'Dermacol': 'dermacol.cz', 'Soaphoria': 'soaphoria.cz', 'EMP Shop': 'emp-shop.cz', 'Freshlabels': 'freshlabels.cz', 'Factcool': 'cs.factcool.com', 'Slippsy.cz': 'slippsy.cz', 'Movavi': 'movavi.com', 'uni-max': 'uni-max.cz', 'Parys.cz': 'parys.cz', 'BestDrive': 'bestdrive.cz', 'Elisdesign.cz': 'elisdesign.cz', 'Supraphonline': 'supraphonline.cz', 'E.ON': 'eon.cz', 'Palmknihy': 'palmknihy.cz', 'Fotbal Tour': 'fotbaltour.cz', 'Legenio': 'legenio.cz', 'Lipoo': 'lipoo.cz', 'Teta drogerie': 'tetadrogerie.cz', 'IDEA nábytek': 'idea-nabytek.cz', 'Loberon': 'loberon.cz', 'Lidl e-shop': 'lidl.cz', 'Lelosi': 'lelosi.cz', 'Vivaco': 'vivaco.cz', 'Sanitino': 'sanitino.cz', 'Manufaktura': 'manufaktura.cz', 'Bezvasport': 'bezvasport.cz', 'iPrice': 'iprice.cz', 'Puella': 'puellavune.cz', 'VýprodejPovlečení': 'vyprodejpovleceni.cz', 'JabkoLevně': 'jabkolevne.cz', 'Martinus': 'martinus.cz', 'Patria Finance': 'finance.patria.cz', 'PODA': 'poda.cz', 'Slavia pojišťovna': 'slavia-pojistovna.cz', 'Mobilegear': 'mobilegear.cz', 'Honzovy longboardy': 'honzovy-longboardy.cz', 'Zlatoproradost': 'zlatoproradost.cz', 'TUI': 'tui.cz', 'Lepší.TV': 'xn--lep-tma39c.tv', 'Čedok': 'cedok.cz', 'Direct pojišťovna': 'direct.cz', 'Breuninger': 'breuninger.com', 'Brasty': 'brasty.cz', 'AXA Assistance': 'axa-assistance.cz', 'Fielmann': 'fielmann.cz', 'Atis': 'atis.cz', 'Sparkys': 'sparkys.cz', 'PuzzleYou': 'puzzleyou.cz', 'AliExpress': 'aliexpress.com', 'Pompo': 'pompo.cz', 'Glami': 'glami.cz', 'Lentiamo': 'lentiamo.cz', 'Apple Music':'music.apple.com','Panda Dome VPN':'pandasecurity.com','Tinder':'tinder.com','GamsGo':'gamsgo.com','NordVPN':'nordvpn.com','Stálý nájem':'stalynajem.cz','Rich Meet Beautiful':'richmeetbeautiful.com','eDarling':'edarling.cz','Oneplay':'oneplay.cz','HBO Max':'hbomax.com','Be2':'be2.cz','Proton VPN':'protonvpn.com','PrivateVPN':'privatevpn.com','Unlocator':'unlocator.com','Badoo':'badoo.com','Surfshark':'surfshark.com','Carvago':'carvago.com','WiTopia':'witopia.com','Prima+':'iprima.cz','Academic Singles':'academicsingles.cz','Ideální nájemce':'idealninajemce.cz','Victoria Milan':'victoriamilan.com','Elite Date':'elitedate.cz','VeePN':'veepn.com','Vodafone':'vodafone.cz','Yellobar':'yellobar.cz','Booking.com':'booking.com','Nazuby.cz':'nazuby.cz',
'HypoSpace':'hypospace.cz','Portu':'portu.cz','Raiffeisenbank':'rb.cz','XTB':'xtb.com','RazDvaPůjčka':'razdvapujcka.cz','Hyponamíru':'hyponamiru.cz','Cofidis':'cofidis.cz','Via SMS':'viasms.cz','Hypotéka České spořitelny':'csas.cz','mBank':'mbank.cz','Ferratum Credit':'ferratum.cz','ExpressCash':'expresscash.cz','Air Bank':'airbank.cz','Movinero':'movinero.cz','Fondee':'fondee.cz','Mutumutu':'mutumutu.cz','Home Credit':'homecredit.cz','Creditea':'creditea.cz','Tipsport':'tipsport.cz','Apollo Games':'apollogames.cz','Investown':'investown.cz','VistaCredit':'vistacredit.cz','Degiro':'degiro.cz','Portu Gallery':'portugallery.cz','Zonky':'zonky.cz','Sazka (Allwyn)':'sazka.cz','Půjčka Plus':'pujckaplus.cz','Flexifin':'flexifin.cz','Binance':'binance.com','MerkurXtip':'merkurxtip.cz','Betano':'betano.cz','ZaploNaSplátky':'zaplo.cz','Česká spořitelna':'csas.cz','Plná peněženka':'plnapenezenka.cz','CoolCredit':'coolcredit.cz','SOSCredit':'soscredit.cz','Star Casino':'starcasino.cz','GrandWin':'grandwin.cz','Revolut':'revolut.com','ProfiCredit':'proficredit.cz','CreditOn':'crediton.cz','Fingood':'fingood.cz','Zaplo':'zaplo.cz','Provident':'provident.cz','Fortuna':'ifortuna.cz','Twisto':'twisto.cz','Tokyo Casino':'tokyo.cz','LuckyBet':'luckybet.cz','Bit.plus':'bit.plus','Trading 212':'trading212.com','CreditGo':'creditgo.cz',
'Sellpy':'sellpy.cz','vidaXL':'vidaxl.cz','Temu':'temu.com','Joom':'joom.com','Od Karla':'odkarla.cz','Sinsay':'sinsay.com','Alori':'alori.cz','Zalando':'zalando.cz','JYSK':'jysk.cz','About You':'aboutyou.cz','Krytoland':'krytoland.cz','Libristo':'libristo.cz','Wolt':'wolt.com','Swappie':'swappie.com','Easylingo':'easylingo.com','Raid: Shadow Legends':'raidshadowlegends.com','Travian Legends':'travian.com','Elvenar':'elvenar.com','World of Tanks':'worldoftanks.eu','Farmerama':'farmerama.com','Enlisted':'enlisted.net','War Thunder':'warthunder.com','World of Warships':'worldofwarships.eu','Star Conflict':'star-conflict.com','Divoké kmeny':'divokekmeny.cz','Grepolis':'grepolis.com','Forge of Empires':'forgeofempires.com','Crossout':'crossout.net','CRSED: F.O.A.D.':'crsed.net','War Robots':'warrobots.com','Upgates':'upgates.cz','Happy Caps':'happycaps.cz',
'Aukro':'aukro.cz','Knihy Dobrovský':'knihydobrovsky.cz','Kamali':'kamali.cz','Openfactor':'openfactor.cz','CreditPortal':'creditportal.cz','ACEMA':'acema.cz','eToro':'etoro.com','Chance':'chance.cz',
'Sephora':'sephora.cz','viagogo':'viagogo.com','Slevomat':'slevomat.cz','Cebia':'cebia.com','4Home':'4home.cz','Asko nábytek':'asko-nabytek.cz','Humanic.net':'humanic.net'}
RUCNE = {'recenze-qrflowy-com': 'scripts/loga-zdroje/qrflowy.png', 'recenze-pokector-com': 'scripts/loga-zdroje/pokector.png', 'recenze-najdihosting-cz': 'scripts/loga-zdroje/najdihosting.png', 'recenze-pranicky-cz': 'scripts/loga-zdroje/pranicky.png', 'recenze-zviratkum-cz': 'scripts/loga-zdroje/zviratkum.png', 'recenze-auty-cz': 'scripts/loga-zdroje/auty.png', 'recenze-hrackarium-cz': 'scripts/loga-zdroje/hrackarium.png', 'recenze-sporteka-cz': 'scripts/loga-zdroje/sporteka.png', 'recenze-jakyinternet-cz': 'scripts/loga-zdroje/jakyinternet.png', 'recenze-koupimnic-cz': 'scripts/loga-zdroje/koupimnic.png', 'recenze-zlevnilo-cz': 'scripts/loga-zdroje/zlevnilo.png', 'recenze-zaletet-cz': 'scripts/loga-zdroje/zaletet.png', 'recenze-slozpc-cz': 'scripts/loga-zdroje/slozpc.png', 'recenze-damenic-cz': 'scripts/loga-zdroje/damenic.png', 'recenze-expirovane-cz': 'scripts/loga-zdroje/expirovane.png', 'recenze-uverko-cz': 'scripts/loga-zdroje/uverko.png', 'recenze-vterinka-cz': 'scripts/loga-zdroje/vterinka.png', 'recenze-vian-cz': 'scripts/loga-zdroje/vian.png', 'recenze-sbalit-cz': 'scripts/loga-zdroje/sbalit.png', 'recenze-alkoholicky-cz': 'scripts/loga-zdroje/alkoholicky.png', 'recenze-kuponmat-cz': 'scripts/loga-zdroje/kuponmat.png', 'recenze-kouzelnydeda-cz': 'scripts/loga-zdroje/kouzelnydeda.png', 'recenze-testjazyka-cz': 'scripts/loga-zdroje/testjazyka.png', 'recenze-repasovanyiphone-cz': 'scripts/loga-zdroje/repasovanyiphone.png', 'recenze-museum-of-bricks': 'scripts/loga-zdroje/museumofbricks.png', 'recenze-zavarovacisklo-cz': 'scripts/loga-zdroje/zavarovacisklo.png', 'recenze-springos-cz': 'scripts/loga-zdroje/springos.png', 'recenze-relaxworld-cz': 'scripts/loga-zdroje/relaxworld.svg', 'recenze-fjallraven-shop-cz': 'scripts/loga-zdroje/fjallraven.png', 'recenze-olpran': 'scripts/loga-zdroje/olpran.svg', 'recenze-sevt-cz': 'scripts/loga-zdroje/sevt.svg', 'recenze-keramikaeshop-cz': 'scripts/loga-zdroje/keramikaeshop.png', 'recenze-knihy-cz': 'scripts/loga-zdroje/knihy-cz.png', 'recenze-barefootboty-cz': 'scripts/loga-zdroje/barefootboty.png', 'recenze-swix-cz': 'scripts/loga-zdroje/swix.svg', 'recenze-kreativni-svet': 'scripts/loga-zdroje/kreativni-svet.png', 'recenze-kabelka-cz': 'scripts/loga-zdroje/kabelka.png', 'recenze-ministerstvo-hracek': 'scripts/loga-zdroje/ministerstvo-hracek.png', 'recenze-manutea': 'scripts/loga-zdroje/manutea.png', 'recenze-merinoobchod': 'scripts/loga-zdroje/merinoobchod.png', 'recenze-nanospace': 'scripts/loga-zdroje/nanospace.png', 'recenze-hotovebryle': 'scripts/loga-zdroje/hotovebryle.png', 'recenze-wikyhracky': 'scripts/loga-zdroje/wikyhracky.png', 'recenze-t-led': 'scripts/loga-zdroje/t-led.png', 'recenze-mikov': 'scripts/loga-zdroje/mikov.svg', 'recenze-little-shoes': 'scripts/loga-zdroje/little-shoes.png', 'recenze-cubenest': 'scripts/loga-zdroje/cubenest.png', 'recenze-outdoormarket': 'scripts/loga-zdroje/outdoormarket.jpg', 'recenze-tlama-games': 'scripts/loga-zdroje/tlama.png', 'recenze-dronpro': 'scripts/loga-zdroje/dronpro.svg', 'recenze-leifheit': 'scripts/loga-zdroje/leifheit.svg', 'recenze-bagmaster': 'scripts/loga-zdroje/bagmaster.svg', 'recenze-vermont': 'scripts/loga-zdroje/vermont.png', 'recenze-triola': 'scripts/loga-zdroje/triola.svg', 'recenze-armyshop': 'scripts/loga-zdroje/armyshop.svg', 'recenze-swissten': 'scripts/loga-zdroje/swissten.png', 'recenze-officeo': 'scripts/loga-zdroje/officeo.png', 'recenze-evona': 'scripts/loga-zdroje/evona.svg', 'recenze-ponozkozrout-cz': 'scripts/loga-zdroje/ponozkozrout.png', 'recenze-lamax': 'scripts/loga-zdroje/lamax.png', 'recenze-jbl-cz': 'scripts/loga-zdroje/jbl.svg', 'recenze-mamido-cz': 'scripts/loga-zdroje/mamido.png', 'recenze-iron-aesthetics': 'scripts/loga-zdroje/iron-aesthetics.svg', 'recenze-bagalio': 'scripts/loga-zdroje/bagalio.svg', 'recenze-karcher': 'scripts/loga-zdroje/karcher.svg', 'recenze-grada': 'scripts/loga-zdroje/grada.svg', 'recenze-concept': 'https://www.concept.cz/img/logo.svg', 'recenze-husky': 'https://www.huskycz.cz/skins/huskycz/img/redesign2026/logo-cz.svg', 'recenze-dratek-cz': 'https://dratek.cz/img/dratek_cz/logo.png?v=2026', 'recenze-4camping': 'scripts/loga-zdroje/4camping.svg', 'recenze-kosmas-cz': 'scripts/loga-zdroje/kosmas.png', 'recenze-sperky-cz': 'scripts/loga-zdroje/sperky.png', 'recenze-4kids-cz': 'scripts/loga-zdroje/4kids.png', 'recenze-zaminutu-cz': 'https://www.zaminutu.cz/userfiles/tmp/eshop-wm.png', 'recenze-factcool': 'https://amio-assets.s3.eu-central-1.amazonaws.com/factcool_logo.png', 'recenze-slippsy-cz': 'https://www.slippsy.cz/themes/Drym3/media/images/logoStd.svg', 'recenze-uni-max': 'https://cdn.myshoptet.com/usr/www.uni-max.cz/user/logos/unimax_orange_rgb_500px-min.png', 'recenze-parys-cz': 'https://www.parys.cz/configuration/0512-parys.cz/css/img/parys-cz-logo.png', 'recenze-bestdrive': 'https://contitrade.scene7.com/is/image/contitrade/BD_Favicon_300-1?wid=300&hei=300&fit=stretch&fmt=png-alpha', 'recenze-elisdesign': 'https://cdn.myshoptet.com/usr/www.elisdesign.cz/user/logos/logo_transparent.png', 'recenze-legenio': 'scripts/loga-zdroje/legenio.png', 'recenze-lipoo': 'https://cdn.myshoptet.com/usr/www.lipoo.cz/user/logos/v__no__n___logo_lipoo.png', 'recenze-idea-nabytek': 'https://www.idea-nabytek.cz/Content/img/idea-nabytek.svg'}  # slug: image address or local file, when the automatic choice is wrong
fold = lambda x: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', re.sub(r'\.(cz|com|net|eu|sk|to|plus)$', '', x.strip().lower())).encode('ascii', 'ignore').decode())
arg = lambda n: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else None
OUT, JEN = arg('--sucho') or 'public/img/loga', set((arg('--jen') or '').split(',')) - {''}
STORES = {}
for x in sl.stores(): STORES.setdefault(fold(x['name']), x)
def svg(data):
    """SVG → 512 px PNG through sharp (already a dependency of the build)."""
    js = "const s=require('sharp');const c=[];process.stdin.on('data',d=>c.push(d)).on('end',async()=>{const b=Buffer.concat(c);const m=await s(b).metadata();const d=Math.min(2400,Math.max(72,72*512/Math.max(m.width,m.height)));process.stdout.write(await s(b,{density:d}).resize(512,512,{fit:'inside'}).png().toBuffer())})"
    p = subprocess.run(['node', '-e', js], input=data, capture_output=True, timeout=30); return Image.open(io.BytesIO(p.stdout)) if p.returncode == 0 and p.stdout else None
def otevri(u):
    b = open(u, 'rb').read() if os.path.exists(u) else requests.get(u, headers=H, timeout=10).content
    if b[:300].lstrip()[:1] == b'<': return svg(b) if b'<svg' in b[:3000] else None
    im = Image.open(io.BytesIO(b))
    if im.format == 'ICO': im = im.ico.getimage(max(im.ico.sizes()))
    im.load(); return im
def orez(im):
    im = im.convert('RGBA'); bb = im.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox(); im = im.crop(bb) if bb else im
    im.thumbnail(BOX, Image.LANCZOS); return im
def prazdne(im):
    """Fully transparent or one flat colour (a white logo on our white tile included)."""
    w = Image.new('RGB', im.size, 'white'); w.paste(im, (0, 0), im); lo_hi = w.convert('L').getextrema(); return lo_hi[1] - lo_hi[0] < 40
def zdroje(d):
    """Icon addresses of a site as (priority, address)."""
    c = []
    for h in dict.fromkeys(('www.' + d if d.count('.') == 1 else d, d)):
        try: r = requests.get('https://' + h, headers=H, timeout=12)
        except Exception: continue
        if r.status_code >= 400: continue
        for t in re.findall(r'<link[^>]+>', r.text):
            rel = (re.search(r'rel=["\']?([^"\'>]+)', t) or ['', ''])[1].lower(); u = re.search(r'href=["\']?([^"\' >]+)', t)
            if not u: continue
            u = urllib.parse.urljoin(r.url, u[1].replace('&amp;', '&')); z = int((re.search(r'sizes=["\']?(\d+)', t) or [0, 0])[1])
            if rel == 'manifest':
                try: c += [(300 if 'svg' in i.get('type', '') + i['src'] else int(re.match(r'\d+', i.get('sizes', '0'))[0]), urllib.parse.urljoin(u, i['src'])) for i in requests.get(u, headers=H, timeout=8).json().get('icons', []) if i.get('purpose', 'any') != 'monochrome']
                except Exception: pass
            elif 'mask-icon' in rel: continue
            elif 'icon' in rel: c.append((300 if '.svg' in u else z or (180 if 'apple' in rel else 16), u))
        c.append((100, urllib.parse.urljoin(r.url, '/apple-touch-icon.png'))); break
    return list(dict.fromkeys(sorted(c, reverse=True)))[:7]
def nej(slug, n, d):
    """(sharpest image, source) or (None, None). An icon beats a wide wordmark: it stays readable in a 54 px tile."""
    if slug in RUCNE: return orez(otevri(RUCNE[slug])), 'rucne'
    best, kde = None, None; mira = lambda im: min(max(im.size), 192)
    def zkus(u, k):
        nonlocal best, kde
        try: im = otevri(u); im = orez(im) if im else None
        except Exception: return
        if im and not prazdne(im) and max(im.size) < 6 * min(im.size) and (not best or mira(im) > mira(best)): best, kde = im, k
    for _, u in zdroje(d) if d else []:
        zkus(u, 'web')
        if best and mira(best) >= 180: return best, kde
    if best and mira(best) >= MIN: return best, kde
    lid = ((STORES.get(fold(n)) or {}).get('meta') or {}).get('store_image')
    if lid:
        try: zkus(requests.get(f'{sl.BASE}/media/{lid}', headers=H, timeout=20).json()['source_url'], 'kuponmat')
        except Exception: pass
    if d and (not best or mira(best) < 128): zkus(f'https://www.google.com/s2/favicons?domain={d}&sz=256', 'google')
    return best, kde
def domena(r):
    n = r['nazev']
    if n in DOM: return DOM[n]
    if re.fullmatch(r'\S+\.(cz|com|net|to|tv)', n): return unicodedata.normalize('NFKD', n).encode('ascii', 'ignore').decode().lower()
    for z in r.get('zdroje') or []:
        h = urllib.parse.urlparse(z[1] if isinstance(z, list) else z.get('url', '')).netloc.replace('www.', '')
        if fold(h.rsplit('.', 1)[0])[:5] == fold(n)[:5]: return h
def one(f):
    r = json.load(open(f)); slug = os.path.basename(f)[:-5]; o = f'public/img/loga/{slug}.webp'
    if set(r['cats']) & EL or 'audiokniha' in r['nazev']: return slug, None, 'produkt'
    old = Image.open(o).size if os.path.exists(o) else None; mam = lambda k: (slug, ['/img/loga/%s.webp' % slug, *old] if old else None, k)  # a kept file always keeps its entry (check-dist lists the small ones that are allowed)
    if JEN and slug not in JEN or old and max(old) >= MIN and '--force' not in sys.argv and slug not in JEN: return mam('mam')
    im, k = nej(slug, r['nazev'], domena(r))
    if not im or max(im.size) < LIMIT and (not old or max(im.size) <= max(old)) or old and k != 'rucne' and max(im.size) <= max(old): return mam('mam' if old and max(old) >= LIMIT else f'NIC {slug} {domena(r)} {im and im.size}')
    os.makedirs(OUT, exist_ok=True)
    for q in (90, 82, 72, 60):
        im.save(f'{OUT}/{slug}.webp', 'WEBP', quality=q, method=6)
        if os.path.getsize(f'{OUT}/{slug}.webp') < 24000: break
    return slug, [f'/img/loga/{slug}.webp', *im.size] if max(im.size) >= LIMIT else None, k if max(im.size) >= LIMIT else f'NIC {slug} {domena(r)} {im.size}'
C = json.load(open('src/data/kategorie.json')); EL = {c['id'] for c in C if c['path'].startswith('/elektronika/')}
with ThreadPoolExecutor(12) as ex: R = list(ex.map(one, sorted(glob.glob('src/content/recenze/*.json'))))
if not arg('--sucho'): json.dump({a: b for a, b, _ in R if b}, open('src/data/loga.json', 'w'), indent=0)
import collections; print(collections.Counter(x[2].split(' ')[0] for x in R)); print('\n'.join(x[2] for x in R if x[2].startswith('NIC')))
json.dump({a: [b, k] for a, b, k in R}, open(os.path.expanduser('~/.cache/loga-stav.json'), 'w'))
