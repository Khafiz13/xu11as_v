#!/usr/bin/env python3
"""Kambag'allik chegarasi — Version 2 (vivid satellite, region overlays, navy/gold cards). Asos: 2026-12-27-gosht/film.py"""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_kamb/'; OUT = D + 'out'; NE = D + 'ne/'
INT = '/usr/share/fonts/opentype/inter/'
def PM(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))
CREAM = (246, 238, 224); GOLD = (226, 186, 98); NAVY = (16, 28, 50)
RED2 = (232, 72, 62); GREEN = (80, 200, 120)

# ---------- words ----------
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 2.2, 2); END0 = VEND + .3
K = dict(kam=T("kambag'al"), xul=T('Xullas'), cheg=T('chegarasi'), s715=T('yetti', 6), kun=T('kuniga'), s24=T('yigirma'), yani=T("Ya'ni"), oila=T('oila'), uch=T('uch'),
         emas=T('emas'), pul=T('pulga'), olti=T('olti'), chiq=T('chiqmaydi'), jahon=T('Jahon'), uch37=T('uch', 22), chiqdi=T('chiqdi'), otg=T("O'tgan"), ikki22=T('ikki', 25.5),
         qoldi=T('qoldi'), eng=T('Eng'), sam=T('Samarqandda'), s265=T('ikki', 29), far=T("Farg'ona"), qash=T('Qashqadaryoda'), s240=T('qirq'), dek=T('Dekabrda'),
         tug=T('tugatildi'), keyin=T('Keyin'), izoh1=T('izoh'), ota=T("o'ta"), xal=T('xalqaro'), siz=T('Sizningcha'), izoh=T('Izohda'), saq=T('Saqlab'), obuna=T('Obuna'), ert=T('ertaga'))
S = K.__getitem__
# ---------- geodata ----------
r = shapefile.Reader(NE + 'ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
G = {}
for sr in r.iterShapeRecords():
    d_ = dict(zip(fl, sr.record)); g = shape(sr.shape.__geo_interface__)
    if g.bounds[0] > 120 or g.bounds[3] < 5 or g.bounds[2] < 25: continue
    G.setdefault(d_['ADM0_A3'], []).append(g.intersection(box(25, 5, 120, 70)).simplify(.01))
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
G.pop("KAB", None)
GU = {k: unary_union(v) for k, v in G.items()}
def merc(lon, lat):
    r_ = math.radians(lat); return lon / 360 + .5, .5 - math.log(math.tan(r_) + 1 / math.cos(r_)) / (2 * math.pi)
class Tex:
    def __init__(self, name):
        z, X0, Y0 = map(int, open(D + name + '.geo').read().split()); self.img = cv2.imread(D + name + '.png')
        self.k = 256 * 2 ** z; self.x0, self.y0 = X0 / 2 ** z, Y0 / 2 ** z; self.h, self.w = self.img.shape[:2]
    def px(self, lon, lat):
        x, y = merc(lon, lat); return ((x - self.x0) * self.k, (y - self.y0) * self.k)
    def pts(self, coords): return np.array([self.px(*c) for c in coords], np.float32)
def vivid(img):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= .85
    o = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    return np.clip(o * np.array([1.04, 1, .94]) * .9 + np.array([6, 2, 0]), 0, 255).astype(np.uint8)
def build(Tx):
    base = vivid(Tx.img)
    for code, ps in G.items():
        for p in ps:
            for q in polys(p): cv2.polylines(base, [np.int32(Tx.pts(q.exterior.coords) * 4)], True, (225, 232, 240), 2, cv2.LINE_AA, 2)
    pyr = [base]
    for _ in range(2): pyr.append(cv2.pyrDown(pyr[-1]))
    return pyr
CA = Tex('wide'); NV = Tex('uzb'); PY = {'CA': build(CA), 'NV': build(NV)}
r1 = shapefile.Reader(NE + 'ne_10m_admin_1_states_provinces.shp'); f1 = [f.name for f in r1.fields[1:]]
REG = {}
for sr in r1.iterShapeRecords():
    d_ = dict(zip(f1, sr.record))
    if d_['adm0_a3'] != 'UZB': continue
    g = shape(sr.shape.__geo_interface__).simplify(.005); n = d_['name']
    if n in REG:
        if REG[n].area > g.area: REG['TashCity'] = g; continue
        REG['TashCity'] = REG[n]
    REG[n] = g
# ---------- camera ----------
V0 = (65.6, 40.9, 1320, .15)
KEYS = [(0, 64.6, 41.3, 1700, .08), (S('xul') - .2, 64.6, 41.3, 1600, .1), (S('eng') - .5, 64.8, 41.0, 1500, .1), (S('eng') + .4, *V0), (S('dek') - .3, *V0),
        (S('siz') - .2, 64.3, 41.0, 1500, .15), (DUR, 64.3, 41.0, 1420, .15)]
def cam(t):
    for a, b in zip(KEYS, KEYS[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / max(1e-6, b[0] - a[0])); lw = math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u
            return [a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(lw), a[4] + (b[4] - a[4]) * u]
    return list(KEYS[-1][1:])
def corners(Tx, lon, lat, wkm, tilt):
    cx, cy = Tx.px(lon, lat); kmpx = 40075 * math.cos(math.radians(lat)) / Tx.k
    wb = wkm / kmpx; wt = wb * (1 + 1.6 * tilt); hv = wb * H / W * (1 - .25 * tilt)
    return np.float32([[cx - wt / 2, cy - hv * .55], [cx + wt / 2, cy - hv * .55], [cx + wb / 2, cy + hv * .45], [cx - wb / 2, cy + hv * .45]]), wb
def view(t):
    lon, lat, wkm, tilt = cam(t)
    src, wb = corners(NV, lon, lat, wkm, tilt); key = 'NV'; Tx = NV
    if src[:, 0].min() < 0 or src[:, 1].min() < 0 or src[:, 0].max() > NV.w or src[:, 1].max() > NV.h:
        src, wb = corners(CA, lon, lat, wkm, tilt); Tx, key = CA, 'CA'
    M = cv2.getPerspectiveTransform(src, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    scale = W / wb; lvl = 0 if scale > .55 else 1 if scale > .28 else 2
    return Tx, key, M, lvl
def P(Tx, M, lon, lat): return cv2.perspectiveTransform(np.float32([[Tx.px(lon, lat)]]), M)[0, 0]
def Pn(Tx, M, coords): return cv2.perspectiveTransform(Tx.pts(coords)[None], M)[0]

def typed(s, t0, t, cps=26): return s[:max(0, int((t - t0) * cps))]
def card(d, x, y, s, t0, t, a, f=None, cx=False, bg=NAVY, ol=GOLD, fg=CREAM):
    if a <= 0: return
    f = f or PM(42, 'ExtraBold'); tw = d.textlength(s, font=f)
    if cx: x = x - tw / 2 - 22
    d.rounded_rectangle([x, y, x + tw + 44, y + f.size + 26], 10, fill=bg + (int(a * .93),), outline=ol + (a,), width=3)
    d.text((x + 22, y + 9), typed(s, t0, t, 34), font=f, fill=fg + (a,))
def ctr(d, y, s, f, col, a, x=W / 2, sw=0):
    if a <= 0: return
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 12, 18, a))
# ---------- subtitles ----------
NUMS = [(["yetti","yuz","o'n","besh","ming","so'm"],"715 ming so'm"),(["yetti","yuz","o'n","besh","ming","so'mga"],"715 ming so'mga"),(["bir","kishiga"],"1 kishiga"),
 (["yigirma","to'rt","ming","so'mga"],"24 ming so'mga"),(["besh","kishilik"],"5 kishilik"),(["uch","million","besh","yuz","yetmish","besh","ming","so'mdan"],"3 575 000 so'mdan"),
 (["olti","kilo"],"6 kilo"),(["besh","yilda"],"5 yilda"),(["uch","million","yetti","yuz","ming"],"3,7 million"),(["ikki","million","ikki","yuz","ming"],"2,2 million"),
 (["ikki","yuz","oltmish","besh","ming."],"265 ming."),(["ikki","yuz","qirq","mingga"],"240 mingga"),(["bir","oy"],"1 oy")]
def build_subs():
    out = []; i = 0
    while i < len(WT):
        hit = None
        for seq, rep in NUMS:
            if [x[2].lower() for x in WT[i:i + len(seq)]] == [q.lower() for q in seq]: hit = (seq, rep); break
        if hit: out.append([WT[i][0], WT[i + len(hit[0]) - 1][1], hit[1]]); i += len(hit[0]); continue
        out.append(list(WT[i])); i += 1
    lines_, cur = [], []
    for w in out:
        if cur and sum(len(x[2]) + 1 for x in cur) + len(w[2]) > 24: lines_.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or sum(len(x[2]) for x in cur) > 18 or w[2][-1] in '.?!:,': lines_.append(cur); cur = []
    if cur: lines_.append(cur)
    return lines_
SUBS = build_subs()
KEYW = {"kambag'al", "hisoblanmaydi", "chegarasi", "emas", "chiqmaydi", "chiqdi", "qoldi", "tugatildi", "o'ta", "xalqaro", "izohda", "viloyatdagi", "qo'shnilarda", "kambag'allik", "samarqandda"}
SUBF = PM(52, 'ExtraBold')
def subtitle(d, t):
    if t >= END0: return
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .3: line = L
    if not line: return
    words = [(w[2], clean(w[2]) in KEYW or any(ch.isdigit() for ch in w[2])) for w in line]
    sp = d.textlength(' ', font=SUBF); tw = sum(d.textlength(w, font=SUBF) for w, _ in words) + sp * (len(words) - 1)
    total = sum(len(w) + 1 for w, _ in words); n = int(total * clip((t - line[0][0] + .05) / .55)); c = 0; x = W / 2 - tw / 2; y = 1560
    for w, hl in words:
        vis = w[:max(0, n - c)]; c += len(w) + 1
        if vis: d.text((x, y), vis, font=SUBF, fill=GOLD if hl else (255, 252, 245), stroke_width=4, stroke_fill=(8, 10, 18))
        x += d.textlength(w, font=SUBF) + sp

VIG = None
POOR = {'Samarkand': 265, 'Ferghana': 239, 'Kashkadarya': 238, 'Andijon': 214}
LABPOS = {'Andijon': (72.75, 40.8), 'Ferghana': (71.7, 40.25), 'Samarkand': (66.4, 39.75), 'Kashkadarya': (66.0, 38.7)}
NAMES = {'Samarkand': 'SAMARQAND', 'Ferghana': "FARG'ONA", 'Kashkadarya': 'QASHQADARYO', 'Andijon': 'ANDIJON'}
def warm(v):
    u = clip((v - 205) / (265 - 205))
    a = np.array([40, 200, 250]); b = np.array([20, 120, 240]); c = np.array([30, 30, 190])
    return tuple(int(x) for x in (a + (b - a) * u * 2 if u < .5 else b + (c - b) * (u - .5) * 2))
def person(d, cx, y, s, col, a):
    """oddiy odam ikonkasi: bosh + yelka"""
    if a <= 0: return
    d.ellipse([cx - s * .22, y, cx + s * .22, y + s * .44], fill=col + (a,), outline=(10, 12, 18, a), width=3)
    d.rounded_rectangle([cx - s * .38, y + s * .5, cx + s * .38, y + s * 1.05], int(s * .2), fill=col + (a,), outline=(10, 12, 18, a), width=3)

def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    def win(t0, t1, r0=.5, r1=.5): return ease((t - t0) / r0) * (1 - ease((t - t1) / r1))
    dim = .45 * (1 - ease((t - S('xul')) / .5)) + .55 * win(S('xul'), S('eng') - .3) + .6 * win(S('dek') - .2, END0 + 3)
    img = (img * (1 - dim)).astype(np.uint8)
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def tint(geoms, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for g in geoms:
            for p in polys(g): cv2.fillPoly(m, [np.int32(np.clip(Pn(Tx, M, p.exterior.coords) / q, -3000, 3000) * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col; np.maximum(al, mf, out=al)
    glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    BL = (60, 200, 250)
    kP = win(S('eng') - .3, S('dek') - .2)
    tint([GU['UZB']], BL, (.4 + .05 * math.sin(t * 4)) * ease((t + .4) / .4) * (1 - kP))
    if kP > 0:
        for i, (n, v) in enumerate(POOR.items()):
            tint([REG[n]], warm(v), .7 * kP * clip((t - S('eng') - i * .25) / .3))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4, gl=True):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2)
            if gl: cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    if kP > 0:
        for n in REG: outline(REG[n], (215, 225, 240), kP, 2, False)
    outline(GU['UZB'], tuple(int(c * (1 - .65 * kP)) for c in BL), ease((t + .2) / 1.0))
    if win(S('sam') - .1, S('far') - .1) > 0: outline(REG['Samarkand'], (255, 255, 255), win(S('sam') - .1, S('far') - .1), 4, False)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def fade(t0, t1): return int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    def lab(lo, la, s, t0, t1, f=None, col=CREAM, dy=0):
        a = fade(t0, t1)
        if a > 0: f = f or PM(44, 'ExtraBold'); x, y = P(Tx, M, lo, la); d.text((x - d.textlength(s, font=f) / 2, y - f.size / 2 + dy), s, font=f, fill=col + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a * 2 // 3))
    def num(s_, t0, t1, col=CREAM, y=1090, n=230):
        a = fade(t0, t1)
        if a > 0: u = ease((t - t0) / .3); ctr(d, y, s_, PM(int(n * (1.2 - .2 * u)), 'Black'), col, a, sw=8)
    RB = dict(cx=True, bg=(150, 30, 30), ol=(255, 255, 255)); GB = dict(cx=True, bg=(25, 110, 60), ol=(255, 255, 255))
    # HOOK
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 170, "OYIGA 715 MING SO'M", PM(84, 'Black'), CREAM, a, sw=5)
        a2 = int(a * clip((t - S('kam') + .05) / .2))
        if a2: z = 1.2 - .2 * ease((t - S('kam') + .05) / .3); ctr(d, 290, "KAMBAG'AL EMAS?", PM(int(96 * z), 'Black'), RED2, a2, sw=5)
        num("715 000", .2, h1, GOLD, 760, 210); ctr(d, 1010, "so'm · 1 kishiga · oyiga", PM(52, 'Bold'), CREAM, fade(.4, h1), sw=4)
    # chegara
    c0, c1 = S('xul'), S('yani') - .1; a = fade(c0, c1)
    if a > 0:
        ctr(d, 170, "KAMBAG'ALLIK CHEGARASI", PM(64, 'Black'), CREAM, a, sw=5); ctr(d, 275, "2026-yil · 1 kishiga, oyiga", PM(44, 'SemiBold'), GOLD, a, sw=3)
        num("715 000", S('s715') - .3, c1, GOLD, 640, 220); ctr(d, 900, "SO'M", PM(80, 'Black'), CREAM, fade(S('s715'), c1), sw=5)
        if t > S('kun') - .1: card(d, W / 2, 1150, "KUNIGA ≈ 24 000 SO'M", S('kun') - .1, t, int(a * clip((t - S('kun') + .1) / .2)), PM(64, 'Black'), **RB)
    # oila
    o0, o1 = S('yani') - .05, S('pul') - .15; a = fade(o0, o1)
    if a > 0:
        ctr(d, 170, "5 KISHILIK OILA", PM(100, 'Black'), CREAM, a, sw=5); ctr(d, 290, "oyiga, jami daromad", PM(44, 'SemiBold'), GOLD, a, sw=3)
        for i in range(5):
            s = 200 if i in (1, 3) else (150 if i != 2 else 135); cx = 140 + i * 200
            person(d, cx, 600 - s * 1.05, s, CREAM if i in (1, 3) else GOLD, fade(S('yani') + i * .12, o1))
        if t > S('uch') - .3:
            u = ease((t - S('uch') + .3) / 1.4); v = int(3575000 * u); ctr(d, 760, f"{v:,}".replace(',', ' '), PM(170, 'Black'), CREAM, a, sw=8)
            ctr(d, 960, "SO'MDAN KO'P TOPSA", PM(56, 'Black'), GOLD, int(a * clip((t - S('uch')) / .3)), sw=4)
        if t > S('emas') - .5: card(d, W / 2, 1160, "RASMAN KAMBAG'AL EMAS", S('emas') - .5, t, int(a * clip((t - S('emas') + .5) / .2)), PM(64, 'Black'), **RB)
    # go'sht
    g0, g1 = S('pul') - .1, S('jahon') - .1; a = fade(g0, g1)
    if a > 0:
        ctr(d, 170, "715 000 SO'MGA", PM(100, 'Black'), CREAM, a, sw=5); ctr(d, 290, "1 kg mol go'shti — 126 000 so'm (dekabr)", PM(40, 'SemiBold'), GOLD, a, sw=3)
        for i in range(6):
            fillu = clip(5.67 - i) * ease((t - S('olti') + .4 - i * .12) / .35); x0 = 100 + (i % 3) * 300; y0 = 470 + (i // 3) * 300
            aa = fade(S('pul') + i * .08, g1)
            d.rounded_rectangle([x0, y0, x0 + 260, y0 + 240], 26, fill=(40, 44, 56, int(aa * .8)), outline=(255, 255, 255, aa), width=4)
            if fillu > 0: d.rounded_rectangle([x0 + 8, y0 + 8, x0 + 8 + 244 * fillu, y0 + 232], 20, fill=(200, 60, 60, aa))
            ctr(d, y0 + 80, "1 KG", PM(64, 'Black'), CREAM, aa, x0 + 130, 4)
        if t > S('chiq') - .3: card(d, W / 2, 1150, "6 KILO HAM CHIQMAYDI", S('chiq') - .3, t, int(a * clip((t - S('chiq') + .3) / .2)), PM(66, 'Black'), **RB)
    # jahon banki
    j0, j1 = S('jahon') - .05, S('eng') - .15; a = fade(j0, j1)
    if a > 0:
        ctr(d, 170, "5 YILDA", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 300, "kambag'allar, million kishi · Jahon banki", PM(40, 'SemiBold'), GOLD, a, sw=3)
        base = 1330; mx = 640
        for cx, nm, v, t0, col in ((300, "CHIQDI", 3.7, S('uch37') - .3, GREEN), (780, "QOLDI", 2.2, S('ikki22') - .3, RED2)):
            u = ease((t - t0) / .7); hgt = mx * v / 3.7 * u; aa = fade(t0 - .2, j1)
            if aa > 0 and u > 0:
                d.rounded_rectangle([cx - 140, base - hgt, cx + 140, base], 16, fill=col + (int(aa * .92),), outline=(255, 255, 255, aa), width=3)
                ctr(d, base - hgt - 150, f"{v * u:.1f}".replace('.', ','), PM(130, 'Black'), CREAM, aa, cx, 6)
            ctr(d, base + 18, nm, PM(52, 'Black'), CREAM, aa, cx, 4)
        ctr(d, 1420, "2021–2025", PM(40, 'Bold'), CREAM, fade(S('uch37') - .3, S('otg')), 300, 3); ctr(d, 1420, "2025 oxiri", PM(40, 'Bold'), CREAM, fade(S('ikki22') - .3, j1), 780, 3)
    # viloyatlar
    r0, r1 = S('eng') - .2, S('dek') - .15; a = fade(r0, r1)
    if a > 0:
        ctr(d, 170, "ENG KO'P KAMBAG'AL", PM(92, 'Black'), CREAM, a, sw=5); ctr(d, 285, "2025-yil oxiri, ming kishi", PM(42, 'SemiBold'), GOLD, a, sw=3)
        for i, (n, v) in enumerate(POOR.items()):
            big = n == 'Samarkand' and S('sam') - .1 < t
            lab(*LABPOS[n], str(v), r0 + .4 + i * .25, r1, PM(84 if big else 60, 'Black'), (255, 225, 120) if big else CREAM)
            lab(*LABPOS[n], NAMES[n], r0 + .4 + i * .25, r1, PM(30, 'Black'), CREAM, dy=58 if n in ('Ferghana', 'Kashkadarya') else -62)
        if t > S('sam') - .1: card(d, W / 2, 380, "1-O'RIN: SAMARQAND — 265 MING", S('sam') - .1, t, int(a * clip((t - S('sam') + .1) / .2)), PM(50, 'Black'), **RB)
    # dekabr
    e0, e1 = S('dek') - .05, S('siz') - .1; a = fade(e0, e1)
    if a > 0:
        ctr(d, 170, "DEKABR 2026", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 290, "parlamentda aytilgan gap", PM(44, 'SemiBold'), GOLD, a, sw=3)
        if t > S('tug') - .6: card(d, W / 2, 520, "«KAMBAG'ALLIK TUGATILDI»", S('tug') - .6, t, int(a * clip((t - S('tug') + .6) / .2)), PM(66, 'Black'), **RB)
        if t > S('keyin') - .1:
            aa = int(a * clip((t - S('keyin') + .1) / .3)); ctr(d, 800, "RASMIY IZOH:", PM(70, 'Black'), GOLD, aa, sw=5)
        if t > S('ota') - .2: card(d, W / 2, 920, "TUGATILGANI — O'TA KAMBAG'ALLIK", S('ota') - .2, t, int(a * clip((t - S('ota') + .2) / .2)), PM(54, 'Black'), **GB)
        if t > S('xal') - .2: card(d, W / 2, 1060, "XALQARO MEZON BO'YICHA", S('xal') - .2, t, int(a * clip((t - S('xal') + .2) / .2)), PM(54, 'Black'), cx=True)
    # savol
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 170, "715 000 SO'MGA", PM(100, 'Black'), CREAM, a, sw=5); ctr(d, 290, "1 OY YASHAB BO'LADIMI?", PM(80, 'Black'), GOLD, a, sw=5)
        if t > S('izoh') - .3: card(d, W / 2, 1000, "IZOHDA YOZING", S('izoh') - .3, t, int(255 * clip((t - S('izoh') + .3) / .25)), PM(60, 'Black'), cx=True)
        if t > S('obuna') - .2: card(d, W / 2, 1180, "ERTAGA: QO'SHNILARDA KAMBAG'AL KIM?", S('obuna') - .2, t, int(255 * clip((t - S('obuna') + .2) / .25)), PM(46, 'Black'), **RB)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: Statistika agentligi (spot.uz 5.03.2026) · Jahon banki · IIV markazi (31.12.2025) · MB Narx tahlili", font=PM(18, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 88), "Sentinel-2 cloudless 2024 © EOX · Natural Earth", font=PM(18, 'Medium'), fill=(255, 255, 255, 140))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .85 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi)
        for s, y, f, col in (("NARXLAR #2 · RAQAMLAR ORTIDAGI O'ZBEKISTON", 640, PM(36, 'SemiBold'), GOLD), ("@xu11as", 700, PM(130, 'ExtraBold'), CREAM),
                             ("OBUNA BO'LING", 885, PM(56, 'Black'), GOLD), ("ERTAGA: QO'SHNILARDA", 980, PM(52, 'ExtraBold'), CREAM), ("KAMBAG'AL KIM HISOBLANADI?", 1045, PM(52, 'ExtraBold'), CREAM)):
            d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=tuple(int(c * k) for c in col))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640), interpolation=cv2.INTER_AREA) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
