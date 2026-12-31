# V5 "qorong'i data xarita" — 1-yanvardan cho'ntakda nima o'zgaradi (Narxlar #5)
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
    xul=T('xullas,'), bir=T('birinchi:'), kam=T('kamida'), olti=T('olti'), ikk=T('ikkinchi'), muddat=T('muddat'), telef=T('telefonga'),
    uch=T('uch', 19), oldin=T('muddatidan'), uchi=T('uchinchi'), samol=T('samolyotda'), ortiq=T('ortiqcha'), oltmish=T('oltmish'), qirq=T('qirq'),
    tort=T("to'rtinchi"), chiq=T('chiqindi'), sak=T('sakkiz', 35), onbir=T('bir', 36.8), besh=T('besh', 38), siz=T('sizningcha,'), izoh=T('izohda'),
    saq=T('saqlab'), obuna=T('obuna'), end=WT[-1][1],
)
S = K.__getitem__
DUR = WT[-1][1] + 2.6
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
    for code, (ps, _) in REG.items():
        k = mode(code)
        if k <= 0:
            for p in ps:
                cv2.polylines(img, [np.int32(np.array([pr(*c, s, cx, cy) for c in p.exterior.coords]) * 4)], True, (95, 88, 82), 2, cv2.LINE_AA, 2)
            continue
        col = (40, 80, 255)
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

DJ = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 120)
fMid = font('Inter-ExtraBold.otf', 54)

def hook_text(t):
    if t < S('xul') - .1: return "10-yanvardan bank kartangizni nolga tushira olmaydi"
    if t < S('bir'): return "Yangi yildan cho'ntagingizda 4 ta o'zgarish"
    if t < S('ikk'): return "1. Kredit uchun kartadan yechish"
    if t < S('uchi'): return "2. Nasiya"
    if t < S('tort'): return "3. Bojxona"
    if t < S('siz'): return "4. Toshkentda chiqindi puli"
    return "Qaysi biri eng muhim?"

def bank_card(d, x, y, a, bal, col=ORANGE):
    if a <= 0: return
    d.rounded_rectangle([x, y, x + 700, y + 420], 34, fill=(48, 44, 60, int(245 * a)), outline=col + (int(255 * a),), width=4)
    d.rounded_rectangle([x + 50, y + 60, x + 150, y + 135], 12, fill=(214, 180, 90, int(255 * a)))
    d.text((x + 50, y + 170), "8600  ••••  ••••  0110", font=MONO, fill=(220, 220, 230, int(255 * a)))
    d.text((x + 50, y + 240), "QOLDIQ", font=MONOs, fill=(170, 170, 180, int(255 * a)))
    d.text((x + 50, y + 275), fmt(bal) + " so'm", font=fNum, fill=col + (int(255 * a),))

def frame(t):
    s, cx, cy = 1.0 + .04 * ease(t / DUR), 0, 0
    tk = S('tort') <= t < S('siz')
    mode = (lambda c: ease((t - S('tort')) / .6) if c == 'UZ-TK' else 0) if tk else (lambda c: .22 * ease(t / .8))
    img = draw_map(t, s, cx, cy, mode)
    dim = .45 if not tk else .2
    if t < .4: dim *= ease(t / .4)
    img = cv2.addWeighted(img, 1 - dim, np.zeros_like(img), dim, 0)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')

    d.rectangle([60, 120, 120, 126], fill=ORANGE)
    d.text((60, 138), "NARXLAR #5 · 1-YANVARDAN NIMA O'ZGARADI", font=fK, fill=ORANGE)
    ht = hook_text(t); starts = [0, S('xul') - .1, S('bir'), S('ikk'), S('uchi'), S('tort'), S('siz')]
    t0 = max(x for x in starts if x <= t + 1e-6); nch = int(len(ht) * clip((t - t0) / (1.2 if t0 == 0 else .7)))
    y = 190; c = 0
    for ln in wrap(d, ht, fBig, W - 120):
        d.text((60, y), ln[:max(0, nch - c)], font=fBig, fill=CREAM, stroke_width=2, stroke_fill=(0, 0, 0, 120)); c += len(ln) + 1; y += 80

    if t < S('xul'):
        a = ease((t - .3) / .4)
        u = ease((t - .6) / 2.2); bal = int(round(2450000 - (2450000 - 680000) * u, -3))
        bank_card(d, 190, 640, a, bal, ORANGE if u < 1 else GREEN)
        k = ease((t - 2.8) / .3)
        tag(d, W / 2, 1160, "KAMIDA 680 000 QOLADI", GREEN, k, fL)
    elif t < S('bir'):
        a = ease((t - S('xul')) / .4) * (1 - ease((t - S('bir') + .3) / .3))
        items = [("1", "Kartadan yechish"), ("2", "Nasiya"), ("3", "Bojxona"), ("4", "Chiqindi puli")]
        for i, (n_, nm) in enumerate(items):
            k = ease((t - S('xul') - .35 - i * .35) / .3) * a; yy0 = 560 + i * 190
            card(d, [140, yy0, 940, yy0 + 150], k)
            if k > 0:
                d.text((190, yy0 + 28), n_, font=fNum, fill=ORANGE + (int(255 * k),))
                d.text((300, yy0 + 42), nm, font=fBig, fill=CREAM + (int(255 * k),))
    elif t < S('ikk'):
        a = ease((t - S('bir')) / .4) * (1 - ease((t - S('ikk') + .3) / .3))
        ctext(d, W / 2, 520, "BANK KREDITNI O'ZI YECHSA", MONO, (210, 210, 210), a)
        u = ease((t - S('kam') + .3) / 1.6); bal = int(round(3200000 - (3200000 - 680000) * u, -3))
        bank_card(d, 190, 580, a, bal, ORANGE if u < 1 else GREEN)
        k = ease((t - S('olti')) / .4) * a
        card(d, [120, 1060, 960, 1380], k, GREEN)
        ctext(d, W / 2, 1085, "BARCHA KARTALARDA", MONO, (200, 230, 200), k)
        ctext(d, W / 2, 1130, "kamida 680 000 so'm", fBig, GREEN, k)
        ctext(d, W / 2, 1225, "qolishi shart · 10-yanvardan", fM, CREAM, k)
        ctext(d, W / 2, 1285, "(eng kam oylikning yarmi)", fM, (190, 190, 190), k)
    elif t < S('uchi'):
        a = ease((t - S('ikk')) / .4) * (1 - ease((t - S('uchi') + .3) / .3))
        card(d, [70, 520, 1010, 1440], a)
        ctext(d, W / 2, 545, "NASIYA · 1-YANVARDAN", MONO, (200, 200, 200), a)
        k = ease((t - S('muddat')) / .4) * a
        ctext(d, W / 2 - 230, 600, "12 oy", fNum, ORANGE, k); ctext(d, W / 2 - 230, 680, "ko'pi bilan", fM, CREAM, k)
        for i in range(12):
            kk = ease((t - S('muddat') - .1 - i * .06) / .2) * k; col_, row = i % 4, i // 4
            bx, by = 600 + col_ * 85, 600 + row * 50
            if kk > 0: d.rounded_rectangle([bx, by, bx + 70, by + 38], 8, fill=ORANGE + (int(220 * kk),))
        k = ease((t - S('telef') + .2) / .4) * a
        d.text((110, 790), "6 mln so'mlik telefon", font=fS, fill=CREAM + (int(255 * k),))
        d.rounded_rectangle([110, 860, 110 + 800 * k, 920], 10, fill=(150, 140, 130, int(230 * k)))
        d.text((130, 868), "narxi: 6 000 000", font=fM, fill=(20, 20, 24, int(255 * k)))
        k2 = ease((t - S('uch')) / .5) * a
        d.text((110, 950), "ustama + jarimalar, ko'pi bilan:", font=fM, fill=CREAM + (int(255 * k2),))
        d.rounded_rectangle([110, 1000, 110 + 400 * k2, 1060], 10, fill=RED + (int(230 * k2),))
        d.text((540, 1003), "3 000 000", font=fL, fill=RED + (int(255 * k2),))
        k3 = ease((t - S('oldin')) / .4) * a
        card(d, [140, 1140, 940, 1380], k3, GREEN)
        ctext(d, W / 2, 1165, "Muddatidan oldin yopsangiz", fM, CREAM, k3)
        ctext(d, W / 2, 1230, "JARIMA YO'Q", fBig, GREEN, k3)
    elif t < S('tort'):
        a = ease((t - S('uchi')) / .4) * (1 - ease((t - S('tort') + .3) / .3))
        card(d, [70, 520, 1010, 1440], a)
        ctext(d, W / 2, 545, "SAMOLYOTDA OLIB KELSANGIZ", MONO, (200, 200, 200), a)
        k = ease((t - S('samol')) / .4) * a
        ctext(d, W / 2, 590, "✈", DJ, ORANGE, k)
        ctext(d, W / 2, 740, "Telefon: 1 200 $", fBig, CREAM, k)
        k = ease((t - S('ortiq') + .1) / .4) * a
        ctext(d, W / 2, 840, "Bojsiz me'yor 1 000 $ · ortiqcha 200 $", fM, (210, 210, 210), k)
        k1 = ease((t - S('oltmish') + .1) / .3) * a; k2 = ease((t - S('qirq') + .1) / .3) * a
        ctext(d, W / 2 - 220, 950, "60 $", fHuge, (170, 160, 150), k1)
        if k2 > 0: d.line([W / 2 - 370, 1045, W / 2 - 70, 1045], fill=RED + (int(255 * k2),), width=10)
        ctext(d, W / 2 + 230, 950, "40 $", fHuge, GREEN, k2)
        ctext(d, W / 2, 1160, "boj to'lovi · 1-yanvardan", fM, CREAM, k2)
        ctext(d, W / 2, 1220, "1 kg uchun kamida: 3 $ → 2 $", fM, (210, 210, 210), k2)
    elif t < S('siz'):
        a = ease((t - S('tort')) / .4) * (1 - ease((t - S('siz') + .3) / .3))
        x, y = pr(*REG['UZ-TK'][1], s, cx, cy)
        tag(d, x - 40, y - 90, "TOSHKENT SH.", CREAM, ease((t - S('tort') - .4) / .4) * a)
        card(d, [70, 1020, 1010, 1470], a)
        ctext(d, W / 2, 1045, "CHIQINDI PULI · 1 KISHIGA, OYIGA", MONO, (200, 200, 200), a)
        k1 = ease((t - S('sak') + .1) / .3) * a; k2 = ease((t - S('onbir') + .1) / .3) * a
        ctext(d, W / 2 - 250, 1095, "8 400", fNum, (170, 160, 150), k1)
        ctext(d, W / 2, 1095, "→", fNum, CREAM, k2)
        ctext(d, W / 2 + 240, 1095, "11 200", fNum, RED, k2)
        ctext(d, W / 2, 1180, "so'm (QQS bilan)", fM, (210, 210, 210), k2)
        k3 = ease((t - S('besh') + .1) / .3) * a
        d.line([130, 1250, 950, 1250], fill=(90, 90, 100, int(255 * k3)), width=2)
        ctext(d, W / 2, 1275, "5 kishilik oila, oyiga", fM, CREAM, k3)
        ctext(d, W / 2, 1330, "42 000 → 56 000 so'm", fBig, ORANGE, k3)
    else:
        a = ease((t - S('siz')) / .4)
        card(d, [100, 560, 980, 1100], a)
        ctext(d, W / 2, 600, "Qaysi biri eng muhim?", fL, CREAM, a)
        for i, nm in enumerate(["Karta", "Nasiya", "Bojxona", "Chiqindi"]):
            bx = 150 + (i % 2) * 400; by = 680 + (i // 2) * 130
            k = ease((t - S('siz') - .2 - i * .12) / .3) * a
            if k > 0:
                d.rounded_rectangle([bx, by, bx + 380, by + 110], 18, fill=(50, 40, 30, int(220 * k)), outline=ORANGE + (int(255 * k),), width=2)
                d.text((bx + 30, by + 22), f"{i + 1}", font=fBig, fill=ORANGE + (int(255 * k),))
                d.text((bx + 100, by + 32), nm, font=fL, fill=CREAM + (int(255 * k),))
        ctext(d, W / 2, 970, "Raqamini izohda yozing", fL, CREAM, ease((t - S('izoh')) / .4))
        k = ease((t - S('obuna') + .1) / .4)
        card(d, [80, 1150, 1000, 1440], k, (255, 220, 120))
        ctext(d, W / 2, 1180, "OBUNA BO'LING", fBig, (255, 220, 120), k)
        ctext(d, W / 2, 1275, "Ertaga: kontrakt puli", fS, CREAM, k)
        ctext(d, W / 2, 1335, "necha oylikka teng?", fS, CREAM, k)

    for a0, a1, tx in SUBS:
        if a0 <= t < a1:
            nn = int(len(tx) * clip((t - a0) / .5)); ls = wrap(d, tx, fS, W - 170); y = 1560
            d.rectangle([60, 1560, 68, 1560 + 62 * len(ls) - 8], fill=ORANGE); c = 0
            for ln in ls:
                d.text((92, y), ln[:max(0, nn - c)], font=fS, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 160)); c += len(ln) + 1; y += 62
    d.text((60, H - 150), "Manba: PQ-294 (14.08.2026), MB 3030-13, Farmon 27.08.2026,", font=fXS, fill=(255, 255, 255, 160))
    d.text((60, H - 122), "Toshkent sh. Kengashi 15.12.2026 · Chegaralar: Natural Earth", font=fXS, fill=(255, 255, 255, 160))
    d.text((W - 210, H - 140), "@xu11as", font=fT, fill=(255, 255, 255, 220))
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2:]]
        cv2.imwrite('out/stills.jpg', np.vstack([np.hstack([cv2.resize(frame(t), (360, 640)) for t in ts[i:i + 5]]) for i in range(0, len(ts), 5)]))
    else:
        nfr = int(DUR * FPS); a, b = int(sys.argv[2]), int(sys.argv[3]) if sys.argv[3] != 'N' else nfr
        for i in range(a, min(b, nfr)): sys.stdout.buffer.write(frame(i / FPS).tobytes())
