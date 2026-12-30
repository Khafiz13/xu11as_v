# V5 "qorong'i data xarita" — Yangi yil dasturxoni viloyatlarda (Narxlar #3)
import sys, json, math, cv2, numpy as np, shapefile
from shapely.geometry import shape
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(FD + n, s)
fK, fBig, fL, fS, fT, fXS = font('Inter-Bold.otf', 34), font('Inter-ExtraBold.otf', 66), font('Inter-ExtraBold.otf', 40), font('Inter-Bold.otf', 46), font('Inter-ExtraBold.otf', 44), font('Inter-Bold.otf', 22)
fHuge, fNum, fM = font('Inter-Black.otf', 150), font('Inter-Black.otf', 64), font('Inter-Bold.otf', 34)
MONO = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 28)
MONOs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 24)
ORANGE, CREAM, BLUE, GREEN, RED = (255, 166, 61), (246, 238, 224), (120, 150, 255), (110, 220, 140), (255, 90, 70)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))

WT = json.load(open('out/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"—').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
K = dict(
    xul=T('xullas'), osh=T('osh'), butun=T('butun'), besh=T('besh'), tosh2=T('toshkent', 19), ikk=T('ikkinchi'),
    surx=T('surxondaryo!'), eng=T('eng', 24), gosh=T("go'shtsiz"), farq=T('farq'), yuz2=T('yuz', 30.3), mand=T('mandarin'),
    siz=T('sizning'), izoh=T('izohda'), saq=T('saqlab'), obuna=T('obuna'), end=WT[-1][1],
)
S = K.__getitem__
DUR = WT[-1][1] + 2.6

# ---------------- data (SKOKA / NarxStat, 16.12.2026, so'm) ----------------
VAL = {'UZ-TK': 507060, 'UZ-SU': 463928, 'UZ-TO': 457409, 'UZ-AN': 443737, 'UZ-JI': 442987, 'UZ-NW': 429922, 'UZ-SA': 425198,
       'UZ-SI': 421422, 'UZ-FA': 421327, 'UZ-QA': 418352, 'UZ-NG': 416233, 'UZ-XO': 404279, 'UZ-BU': 403823, 'UZ-QR': 385863}
YEARS = [(2021, 272894), (2022, 301631), (2023, 375439), (2024, 372547), (2025, 411749), (2026, 430768)]

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        tt = (cur + ' ' + w).strip()
        if d.textlength(tt, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = tt
    return lines + [cur]

def load():
    r = shapefile.Reader('ne/ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]; land = {}
    for sr in r.iterShapeRecords():
        d = dict(zip(fl, sr.record))
        if d['ADM0_A3'] in ('UZB', 'KAZ', 'KGZ', 'TJK', 'TKM', 'AFG', 'IRN', 'CHN'):
            g = shape(sr.shape.__geo_interface__).simplify(.01); land[d['ADM0_A3']] = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
    r = shapefile.Reader('ne/ne_10m_admin_1_states_provinces.shp'); fl = [f.name for f in r.fields[1:]]; reg = {}
    for sr in r.iterShapeRecords():
        d = dict(zip(fl, sr.record))
        if d['adm0_a3'] == 'UZB':
            g = shape(sr.shape.__geo_interface__).simplify(.005); c = g.representative_point()
            reg[d['iso_3166_2']] = (list(g.geoms) if g.geom_type == 'MultiPolygon' else [g], (c.x, c.y))
    return land, reg
LAND, REG = load()
REG['UZ-TK'] = (REG['UZ-TK'][0], (69.27, 41.31))

LON0, LAT0, SC = 64.6, 41.3, 74.0
def pr(lo, la, s=1.0, cx=0.0, cy=0.0):
    return ((lo - LON0 - cx) * SC * s * math.cos(math.radians(41)) + W / 2, -(la - LAT0 - cy) * SC * s + 820)

rng = np.random.default_rng(3); n = cv2.resize(rng.random((24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
n = cv2.GaussianBlur(n, (0, 0), 30); n = (n - n.min()) / (n.max() - n.min())
BG = np.full((H, W, 3), (24, 20, 18), np.uint8); BG[cv2.Canny((n * 22).astype(np.uint8) * 10, 5, 10) > 0] = (52, 46, 40)
yy, xx = np.mgrid[0:H, 0:W]
VIG = cv2.merge([(1 - .55 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2, 0, 1)).astype(np.float32)] * 3)

def colour(v):  # BGR: dark amber -> bright orange -> red-orange
    u = (v - 385000) / (507060 - 385000); u = clip(u)
    c0, c1 = np.array((40, 110, 200.)), np.array((40, 60, 255.))
    return tuple(int(x) for x in (c0 + (c1 - c0) * u) * (.55 + .45 * u))

def draw_map(t, s, cx, cy, mode):
    img = BG.copy(); layer = np.zeros_like(img)
    for code, ps in LAND.items():
        for p in ps:
            pts = np.array([pr(*c, s, cx, cy) for c in p.exterior.coords], np.float32)
            cv2.fillPoly(layer, [np.int32(pts * 4)], (46, 42, 40), cv2.LINE_AA, 2)
            cv2.polylines(layer, [np.int32(pts * 4)], True, (80, 74, 70), 2, cv2.LINE_AA, 2)
    img = cv2.max(img, layer); glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    order = sorted(VAL, key=lambda k: VAL[k])
    for code, (ps, _) in REG.items():
        k = mode(code)
        if k <= 0:
            for p in ps:
                cv2.polylines(img, [np.int32(np.array([pr(*c, s, cx, cy) for c in p.exterior.coords]) * 4)], True, (95, 88, 82), 2, cv2.LINE_AA, 2)
            continue
        col = colour(VAL[code])
        for p in ps:
            pts = np.int32(np.array([pr(*c, s, cx, cy) for c in p.exterior.coords]) * 4)
            fill = img.copy(); cv2.fillPoly(fill, [pts], col, cv2.LINE_AA, 2)
            img = cv2.addWeighted(img, 1 - .85 * k, fill, .85 * k, 0)
            cv2.polylines(img, [pts], True, (150, 200, 255), 2, cv2.LINE_AA, 2)
            cv2.polylines(glow, [pts // 8], True, tuple(int(v * k) for v in (40, 130, 255)), 5, cv2.LINE_AA)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 7), (W, H)))
    return (img.astype(np.float32) * VIG).astype(np.uint8)

def card(d, box, a, outline=ORANGE):
    if a <= 0: return
    d.rounded_rectangle(box, 22, fill=(26, 26, 32, int(235 * a)), outline=outline + (int(255 * a),), width=3)
def ctext(d, x, y, tx, f, col, a, stroke=0):
    if a <= 0: return
    tw = d.textlength(tx, font=f); d.text((x - tw / 2, y), tx, font=f, fill=col + (int(255 * a),), stroke_width=stroke, stroke_fill=(0, 0, 0, int(160 * a)))
def tag(d, x, y, tx, col, a, f=MONO):
    if a <= 0: return
    tw = d.textlength(tx, font=f); h = f.size + 16
    d.rounded_rectangle([x - tw / 2 - 14, y - h / 2, x + tw / 2 + 14, y + h / 2], 10, fill=(18, 18, 22, int(225 * a)), outline=col + (int(255 * a),), width=2)
    d.text((x - tw / 2, y - f.size / 2 - 2), tx, font=f, fill=col + (int(255 * a),))
def fmt(v): return f"{v:,}".replace(',', ' ')

SUBS = []
def build_subs():
    chunk, st = [], None
    for i, (a, b, w) in enumerate(WT):
        if st is None: st = a
        chunk.append(w)
        brk = w[-1] in '.?!,:' or len(chunk) >= 5
        if brk and len(' '.join(chunk)) >= 9 or len(chunk) >= 6 or i == len(WT) - 1:
            nxt = WT[i + 1][0] if i + 1 < len(WT) else b + 1.5
            SUBS.append((st, min(nxt, b + 1.2), ' '.join(chunk).replace(' —', ''))); chunk, st = [], None
build_subs()

def hook_text(t):
    if t < S('xul') - .1: return "Yangi yil dasturxoni: Toshkentda yarim million so'mdan oshdi"
    if t < S('butun'): return "18 ta mahsulot, 8–10 kishilik dasturxon"
    if t < S('tosh2'): return "5 yilda: 273 ming → 431 ming so'm"
    if t < S('eng'): return "Qaysi viloyatda eng qimmat?"
    if t < S('mand'): return "Go'shtsiz dasturxon deyarli qimmatlamagan"
    if t < S('siz'): return "Bu hisobga kirmagan"
    return "Sizda necha pulga tushdi?"

def frame(t):
    # camera
    if t < S('xul'): s, cx, cy = 1.0 + .05 * ease(t / 6), 0, 0
    elif t < S('tosh2'): s, cx, cy = 1.05, 0, 0
    elif t < S('eng'): k = ease((t - S('tosh2')) / 1.2); s, cx, cy = 1.05, 0, .3 * k
    else: s, cx, cy = 1.0, 0, 0
    if t < S('xul'):
        mode = lambda c: ease((t - .3) / .6) if c == 'UZ-TK' else (ease((t - 3.6) / .6) if c == 'UZ-QR' else 0)
    elif t < S('tosh2'):
        mode = lambda c: .35 if c in ('UZ-TK', 'UZ-QR') else 0
    elif t < S('mand'):
        order = sorted(VAL, key=lambda k: -VAL[k])
        mode = lambda c: ease((t - S('tosh2') - .15 * order.index(c)) / .5)
    else:
        mode = lambda c: .25
    img = draw_map(t, s, cx, cy, mode)
    dim = 0.0
    if S('xul') - .2 < t < S('tosh2'): dim = .55 * ease((t - S('xul') + .2) / .4) * (1 - ease((t - S('tosh2') + .4) / .4))
    if t > S('eng') - .2: dim = .6 * ease((t - S('eng') + .2) / .4)
    if dim > 0: img = cv2.addWeighted(img, 1 - dim, np.zeros_like(img), dim, 0)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')

    # top chrome
    d.rectangle([60, 120, 120, 126], fill=ORANGE)
    d.text((60, 138), "NARXLAR #3 · YANGI YIL DASTURXONI", font=fK, fill=ORANGE)
    ht = hook_text(t); starts = [0, S('xul') - .1, S('butun'), S('tosh2'), S('eng'), S('mand'), S('siz')]
    t0 = max(x for x in starts if x <= t + 1e-6); nch = int(len(ht) * clip((t - t0) / (1.4 if t0 == 0 else .8)))
    y = 190; c = 0
    for ln in wrap(d, ht, fBig, W - 120):
        d.text((60, y), ln[:max(0, nch - c)], font=fBig, fill=CREAM, stroke_width=2, stroke_fill=(0, 0, 0, 120)); c += len(ln) + 1; y += 80

    # scene overlays
    if t < S('xul'):
        a1 = ease((t - .6) / .4); x, y = pr(*REG['UZ-TK'][1], s, cx, cy)
        tag(d, x + 60, y - 70, "TOSHKENT SH.", CREAM, a1); tag(d, x + 60, y - 18, "507 000 so'm", ORANGE, a1, fL)
        a2 = ease((t - 4.0) / .4); x, y = pr(*REG['UZ-QR'][1], s, cx, cy)
        tag(d, x + 40, y - 30, "QORAQALPOG'ISTON", CREAM, a2); tag(d, x + 40, y + 22, "386 000 so'm", ORANGE, a2, fL)
    elif t < S('butun'):
        a = ease((t - S('xul')) / .4) * (1 - ease((t - S('butun') + .3) / .3))
        card(d, [90, 520, 990, 1300], a)
        ctext(d, W / 2, 560, "BOZORDAGI SAVAT", MONO, (200, 200, 200), a)
        ctext(d, W / 2, 600, "18 ta mahsulot", fBig, CREAM, a)
        items = [("Osh", S('osh')), ("Olivye", T('olivye,')), ("Tovuq", T('tovuq,')), ("Baliq", T('baliq,')), ("Tort", T('tort')), ("Meva", T('meva,'))]
        for i, (nm, ts) in enumerate(items):
            k = ease((t - ts + .1) / .3) * a; col, row = i % 2, i // 2
            bx, by = 150 + col * 400, 730 + row * 140
            if k > 0:
                d.rounded_rectangle([bx, by, bx + 380, by + 110], 18, fill=(50, 40, 30, int(220 * k)), outline=ORANGE + (int(255 * k),), width=2)
                ctext(d, bx + 190, by + 26, nm, fL, CREAM, k)
        k = ease((t - T('sakkiz-o\'n') + .1) / .3) * a
        ctext(d, W / 2, 1180, "8–10 kishilik · 7 ta taom", fS, ORANGE, k)
    elif t < S('tosh2'):
        a = ease((t - S('butun')) / .4) * (1 - ease((t - S('tosh2') + .3) / .3))
        card(d, [70, 520, 1010, 1380], a)
        ctext(d, W / 2, 555, "O'ZBEKISTON BO'YICHA O'RTACHA", MONO, (200, 200, 200), a)
        kk = ease((t - S('butun')) / 1.2); kb = ease((t - S('besh')) / .8)
        val = 430768 if t < S('besh') else 430768
        ctext(d, W / 2, 600, fmt(int(round(430768 * (.6 + .4 * kk), -3))) + " so'm", fNum, ORANGE, a)
        ctext(d, W / 2, 690, "2026-yil, dekabr o'rtasi", fM, (210, 210, 210), a)
        base, top = 1300, 790; mx = 430768
        for i, (yr, v) in enumerate(YEARS):
            k = (kb if i < 5 else kk) * a
            if k <= 0: continue
            bx = 120 + i * 145; h = (base - top - 60) * v / mx * k
            colr = ORANGE if yr == 2026 else ((255, 230, 150) if yr == 2021 else (150, 140, 130))
            d.rounded_rectangle([bx, base - h, bx + 110, base], 10, fill=colr + (int(230 * k),))
            ctext(d, bx + 55, base - h - 42, f"{round(v / 1000)}k", MONOs, CREAM, k)
            ctext(d, bx + 55, base + 12, str(yr), MONOs, (200, 200, 200), k)
    elif t < S('eng'):
        order = sorted(VAL, key=lambda k: -VAL[k])
        for code, ox, oy, nm in [('UZ-TK', 70, -60, 'TOSHKENT SH.'), ('UZ-SU', 230, -10, 'SURXONDARYO'), ('UZ-QR', 90, 20, "QORAQALPOG'ISTON")]:
            a = ease((t - S('tosh2') - .15 * order.index(code) - .3) / .4)
            if code == 'UZ-SU': a = ease((t - S('surx') + .2) / .4)
            x, y = pr(*REG[code][1], s, cx, cy); rk = order.index(code) + 1
            tag(d, x + ox, y + oy - 26, f"{rk}. {nm}", CREAM, a); tag(d, x + ox, y + oy + 26, f"{round(VAL[code] / 1000)} ming", ORANGE, a, fL)
        # ranking strip
        a = ease((t - S('tosh2') - .5) / .5)
        card(d, [60, 1190, 1020, 1530], a)
        for i, code in enumerate(order[:3] + [order[-1]]):
            nm = {'UZ-TK': "Toshkent sh.", 'UZ-SU': 'Surxondaryo', 'UZ-TO': 'Toshkent vil.', 'UZ-QR': "Qoraqalpog'iston"}[code]
            rk = order.index(code) + 1; yy2 = 1215 + i * 76
            k = a if code != 'UZ-SU' else ease((t - S('surx') + .2) / .4)
            col = RED if code == 'UZ-SU' else CREAM
            d.text((100, yy2), f"{rk}.", font=fL, fill=ORANGE + (int(255 * k),))
            d.text((175, yy2), nm, font=fL, fill=col + (int(255 * k),))
            tw = d.textlength(fmt(VAL[code]), font=fL); d.text((980 - tw, yy2), fmt(VAL[code]), font=fL, fill=col + (int(255 * k),))
    elif t < S('mand'):
        a = ease((t - S('eng')) / .4) * (1 - ease((t - S('mand') + .3) / .3))
        card(d, [70, 520, 1010, 1440], a)
        ctext(d, W / 2, 550, "DASTURXON: 2025 → 2026", MONO, (200, 200, 200), a)
        rows = [("Go'sht bilan", 411749, 430768, S('eng')), ("Go'shtsiz", 304518, 304843, S('gosh'))]
        for i, (nm, v0, v1, ts) in enumerate(rows):
            k = ease((t - ts) / .6) * a; y0 = 610 + i * 230
            d.text((110, y0), nm, font=fS, fill=CREAM + (int(255 * k),))
            for j, (v, colr) in enumerate([(v0, (150, 140, 130)), (v1, ORANGE)]):
                w = 560 * v / 430768 * k; yb = y0 + 64 + j * 62
                d.rounded_rectangle([110, yb, 110 + w, yb + 50], 10, fill=colr + (int(230 * k),))
                d.text((130 + w, yb + 6), f"{round(v / 1000)} ming", font=fM, fill=CREAM + (int(255 * k),))
        k = ease((t - S('gosh') - .6) / .4) * a
        tag(d, W / 2, 1100 - 40, "deyarli o'zgarmagan", GREEN, k, fM)
        k = ease((t - S('farq')) / .4) * a
        d.line([110, 1135, 970, 1135], fill=(90, 90, 100, int(255 * k)), width=2)
        ctext(d, W / 2, 1155, "1 kg MOL GO'SHTI (bozor)", MONO, (200, 200, 200), k)
        k2 = ease((t - S('yuz2') + .2) / .4) * a
        ctext(d, W / 2 - 220, 1215, "107 000", fNum, (170, 160, 150), k)
        ctext(d, W / 2, 1215, "→", fNum, CREAM, k2)
        ctext(d, W / 2 + 230, 1215, "126 000", fNum, RED, k2)
        ctext(d, W / 2, 1310, "so'm · 2025 → 2026", fM, (210, 210, 210), k)
    elif t < S('siz'):
        a = ease((t - S('mand')) / .4) * (1 - ease((t - S('siz') + .3) / .3))
        card(d, [120, 640, 960, 1220], a, RED)
        ctext(d, W / 2, 680, "HISOBGA KIRMAGAN", MONO, (220, 200, 200), a)
        for i, (nm, w) in enumerate([("Mandarin", 'mandarin,'), ("Kolbasa", 'kolbasa,'), ("Shirinlik", 'shirinlik'), ("Ichimlik", 'shirinlik')]):
            k = ease((t - T(w) + .1 - (0 if i < 3 else -.5)) / .3) * a
            y0 = 760 + i * 105
            d.line([360, y0 + 34, 720, y0 + 34], fill=RED + (int(255 * k),), width=5)
            ctext(d, W / 2, y0, nm, fBig, CREAM, k)
    else:
        a = ease((t - S('siz')) / .4)
        card(d, [100, 600, 980, 1080], a)
        ctext(d, W / 2, 650, "Sizning dasturxoningiz", fL, CREAM, a)
        ctext(d, W / 2, 710, "necha pul?", fHuge, ORANGE, a)
        ctext(d, W / 2, 900, "Viloyatingiz va summani", fM, (220, 220, 220), ease((t - S('izoh')) / .4))
        ctext(d, W / 2, 950, "izohda yozing", fL, CREAM, ease((t - S('izoh')) / .4))
        k = ease((t - S('obuna') + .1) / .4)
        card(d, [80, 1150, 1000, 1440], k, (255, 220, 120))
        ctext(d, W / 2, 1180, "OBUNA BO'LING", fBig, (255, 220, 120), k)
        ctext(d, W / 2, 1275, "Ertaga: dorixonalar qancha", fS, CREAM, k)
        ctext(d, W / 2, 1335, "ortiqcha pul oldi?", fS, CREAM, k)

    # subtitles
    for a0, a1, tx in SUBS:
        if a0 <= t < a1:
            nn = int(len(tx) * clip((t - a0) / .5)); ls = wrap(d, tx, fS, W - 170); y = 1560
            d.rectangle([60, 1560, 68, 1560 + 62 * len(ls) - 8], fill=ORANGE); c = 0
            for ln in ls:
                d.text((92, y), ln[:max(0, nn - c)], font=fS, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 160)); c += len(ln) + 1; y += 62
    d.text((60, H - 150), "Narxlar: NarxStat (Statistika qo'mitasi), 16.12.2026", font=fXS, fill=(255, 255, 255, 160))
    d.text((60, H - 122), "Hisob: SKOKA (kursiv.media 22.12.2026) · Chegaralar: Natural Earth", font=fXS, fill=(255, 255, 255, 160))
    d.text((W - 210, H - 140), "@xu11as", font=fT, fill=(255, 255, 255, 220))
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2:]]
        cv2.imwrite('out/stills.jpg', np.vstack([np.hstack([cv2.resize(frame(t), (360, 640)) for t in ts[i:i + 5]]) for i in range(0, len(ts), 5)]))
    else:
        nfr = int(DUR * FPS); a, b = int(sys.argv[2]), int(sys.argv[3]) if sys.argv[3] != 'N' else nfr
        for i in range(a, min(b, nfr)): sys.stdout.buffer.write(frame(i / FPS).tobytes())
