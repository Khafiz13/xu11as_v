#!/usr/bin/env python3
"""Kontrakt necha oylik — Version 2 (vivid satellite, region overlays, navy/gold cards). Asos: 2026-12-31-dori/film.py"""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_kontrakt/'; OUT = D + 'out'; NE = D + 'ne/'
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
K = dict(neg=T('Nega'), tort=T("to'rt"), xul=T('Xullas'), yil1=T('bir', 6), o16=T("o'n", 6), bu=T('Bu'), y22=T('yigirma'), kon=T('Kontrakt', 14), tez=T('tez'),
         tosh=T('Toshkent', 18), ikki=T('qariyb'), nav=T('Navoiyda'), qash=T('Qashqadaryo', 25), surx=T('Surxondaryoda'), tort2=T("to'rt", 27),
         mil=T('Milliy'), s81=T('sakkiz'), lek=T('Lekin'), uch=T('uch', 34), o37=T("o'ttiz"), bu2=T('Bu', 38), y75=T('yetti', 39),
         siz=T('Sizning'), izoh=T('Izohda'), saq=T('Saqlab'), obuna=T('Obuna'), ert=T('ertaga'))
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
KEYS = [(0, 66.0, 39.2, 900, .1), (S('xul') - .3, 66.0, 39.2, 820, .12), (S('xul') + .4, 69.2, 41.3, 520, .12), (S('kon') - .3, 69.2, 41.3, 480, .12),
        (S('tosh') - .4, 64.4, 41.0, 1500, .1), (S('mil') - .5, 64.4, 41.0, 1450, .1), (S('mil') + .3, 69.2, 41.3, 520, .12), (S('siz') - .4, 69.2, 41.3, 480, .12),
        (S('siz') + .4, 64.3, 41.0, 1500, .15), (DUR, 64.3, 41.0, 1420, .15)]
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
    f = fit(d, s, f or PM(42, 'ExtraBold'), W - 130); tw = d.textlength(s, font=f)
    if cx: x = x - tw / 2 - 22
    d.rounded_rectangle([x, y, x + tw + 44, y + f.size + 26], 10, fill=bg + (int(a * .93),), outline=ol + (a,), width=3)
    d.text((x + 22, y + 9), typed(s, t0, t, 34), font=f, fill=fg + (a,))
def fit(d, s, f, mx=W - 70):
    while d.textlength(s, font=f) > mx and f.size > 20: f = f.font_variant(size=f.size - 2)
    return f
def ctr(d, y, s, f, col, a, x=W / 2, sw=0):
    if a <= 0: return
    f = fit(d, s, f)
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 12, 18, a))
# ---------- subtitles ----------
NUMS = [(["to'rt", "yarim", "oylik"], "4,5 oylik"), (["bir", "yillik"], "1 yillik"), (["o'n", "olti", "million", "yetti", "yuz", "ming"], "16,7 million"),
        (["yigirma", "ikki", "million", "besh", "yuz", "ming!"], "22,5 million!"), (["ikki", "baravar"], "2 baravar"),
        (["o'n", "ikki", "million", "uch", "yuz", "ming."], "12,3 million."), (["ikki", "oylik."], "2 oylik."), (["ikki", "yarim", "oylik."], "2,5 oylik."),
        (["to'rt", "yarim", "oylik."], "4,5 oylik."), (["sakkiz", "million", "bir", "yuz", "ming."], "8,1 million."), (["uch", "baravargacha"], "3 baravargacha"),
        (["o'ttiz", "yetti", "million."], "37 million."), (["yetti", "yarim", "oylik"], "7,5 oylik")]
DEF_SUBS = None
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
SUBS = build_subs()
KEYW = {"qashqadaryolik", "yuristlikka", "maoshini", "kontrakt", "qimmatladi", "tez", "oylik", "oylik.", "qashqadaryo", "surxondaryoda", "navoiyda", "ball", "yetmasa",
        "izohda", "viloyatingizda", "ruxsatnoma", "maosh", "yuristlikda"}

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
# o'rtacha oylik, yanvar–sentabr 2026, ming so'm (Milliy statistika qo'mitasi, spot.uz / kursiv.media 27.10.2026)
WAGE = {'TashCity': 12300.8, 'Navoi': 8820.5, 'Tashkent': 6889.9, 'Bukhoro': 5840.9, 'Andijon': 5765.4, 'Sirdaryo': 5736.0, 'Karakalpakstan': 5676.8,
        'Khorezm': 5623.2, 'Jizzakh': 5506.4, 'Namangan': 5395.9, 'Ferghana': 5383.3, 'Samarkand': 5373.4, 'Surkhandarya': 4988.9, 'Kashkadarya': 4969.7}
TDYU = 22496.7
VAL = {k: TDYU / v for k, v in WAGE.items()}   # necha oylik
SHOW = [('TashCity', '≈ 2 OYLIK', 'TOSHKENT SH.', 'tosh'), ('Navoi', '2,5 OYLIK', 'NAVOIY', 'nav'),
        ('Kashkadarya', '4,5 OYLIK', 'QASHQADARYO', 'qash'), ('Surkhandarya', '4,5 OYLIK', 'SURXONDARYO', 'surx')]
LO, HI = min(VAL.values()), max(VAL.values())
def warm(v):
    u = clip((v - LO) / (HI - LO))
    a = np.array([40, 200, 250]); b = np.array([20, 120, 240]); c = np.array([30, 30, 190])
    return tuple(int(x) for x in (a + (b - a) * u * 2 if u < .5 else b + (c - b) * (u - .5) * 2))
def cap(d, cx, cy, s, col, a):
    """bitiruvchi qalpoq belgisi"""
    if a <= 0: return
    w = s; h = s * .32
    d.polygon([(cx - w / 2, cy), (cx, cy - h), (cx + w / 2, cy), (cx, cy + h)], fill=col + (a,), outline=(255, 255, 255, a))
    d.rectangle([cx - w * .28, cy + h * .35, cx + w * .28, cy + h * 1.15], fill=col + (a,), outline=(255, 255, 255, a), width=2)
    d.line([(cx + w * .42, cy + 2), (cx + w * .42, cy + h * 1.5)], fill=(255, 225, 120, a), width=4)

def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    def win(t0, t1, r0=.5, r1=.5): return ease((t - t0) / r0) * (1 - ease((t - t1) / r1))
    dim = .35 + .3 * win(S('xul'), S('tosh') - .3) + .3 * win(S('mil') - .2, END0 + 3)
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
    kP = win(S('tosh') - .3, S('mil') - .2)
    kH = 1 - ease((t - S('xul') + .3) / .4)   # hook: Qashqadaryo qizil
    tint([GU['UZB']], BL, (.35 + .05 * math.sin(t * 4)) * ease((t + .4) / .4) * (1 - kP) * (1 - .6 * kH))
    if kH > 0: tint([REG['Kashkadarya']], (40, 40, 210), (.6 + .1 * math.sin(t * 6)) * kH * ease((t - .3) / .4))
    if kP > 0:
        order = sorted(VAL, key=lambda n: VAL[n])
        for i, n in enumerate(order):
            tint([REG[n]], warm(VAL[n]), .72 * kP * clip((t - S('tosh') - i * .08) / .3))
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
    if kH > 0: outline(REG['Kashkadarya'], (255, 255, 255), kH * ease((t - .2) / .8), 5)
    outline(GU['UZB'], tuple(int(c * (1 - .65 * kP)) for c in BL), ease((t + .2) / 1.0))
    nxt = {'tosh': 'nav', 'nav': 'qash', 'qash': 'mil', 'surx': 'mil'}
    for n, _, _, k in SHOW:
        w_ = win(S(k) - .1, S(nxt[k]) - .1)
        if w_ > 0: outline(REG[n], (255, 255, 255), w_, 5, False)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def fade(t0, t1): return int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    def num(s_, t0, t1, col=CREAM, y=1090, n=230):
        a = fade(t0, t1)
        if a > 0: u = ease((t - t0) / .3); ctr(d, y, s_, PM(int(n * (1.2 - .2 * u)), 'Black'), col, a, sw=8)
    RB = dict(cx=True, bg=(150, 30, 30), ol=(255, 255, 255)); GB = dict(cx=True, bg=(25, 110, 60), ol=(255, 255, 255))
    # HOOK
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 170, "QASHQADARYOLIK OTA", PM(88, 'Black'), CREAM, a, sw=5)
        ctr(d, 285, "YURISTLIKKA O'QITISH UCHUN", PM(62, 'Black'), GOLD, fade(.9, h1), sw=5)
        for i in range(3): cap(d, 340 + i * 200, 470, 130, (30, 40, 80), fade(1.6 + i * .12, h1))
        if t > S('tort') - .2:
            u = ease((t - S('tort') + .2) / .8); num(f"{4.5 * u:.1f}".replace('.', ','), S('tort') - .2, h1, RED2, 620, 280)
            ctr(d, 930, "OYLIK MAOSHI", PM(86, 'Black'), CREAM, fade(S('tort') + .2, h1), sw=5)
            ctr(d, 1045, "1 yillik kontrakt · 2026/2027", PM(44, 'SemiBold'), GOLD, fade(S('tort') + .4, h1), sw=3)
    # TDYU
    c0, c1 = S('xul'), S('kon') - .15; a = fade(c0, c1)
    if a > 0:
        ctr(d, 170, "YURIDIK UNIVERSITET", PM(92, 'Black'), CREAM, a, sw=5); ctr(d, 285, "TDYU · kunduzgi bakalavr · 1 yillik kontrakt", PM(40, 'SemiBold'), GOLD, a, sw=3)
        if t > S('o16') - .3:
            a1 = fade(S('o16') - .3, c1)
            ctr(d, 470, "2025/2026", PM(52, 'Bold'), CREAM, a1, sw=4)
            u = ease((t - S('o16') + .3) / .8); ctr(d, 540, f"{16.7 * u:.1f}".replace('.', ',') + " MLN", PM(150, 'Black'), CREAM, a1, sw=7)
        if t > S('bu') - .2:
            a2 = fade(S('bu') - .2, c1)
            d.polygon([(W/2-40,770),(W/2+40,770),(W/2,830)], fill=RED2+(a2,))
            ctr(d, 860, "2026/2027", PM(52, 'Bold'), GOLD, a2, sw=4)
            u = ease((t - S('y22') + .2) / .9); num(f"{16.7 + (22.5 - 16.7) * u:.1f}".replace('.', ',') + " MLN", S('y22') - .2, c1, GOLD, 930, 170)
        if t > S('y22') + 1.2: card(d, W / 2, 1210, "1 YILDA +5,8 MLN SO'M", S('y22') + 1.2, t, int(a * clip((t - S('y22') - 1.2) / .2)), PM(60, 'Black'), **RB)
    # kontrakt vs oylik
    k0, k1 = S('kon') - .1, S('tosh') - .2; a = fade(k0, k1)
    if a > 0:
        ctr(d, 170, "BIR YILDA QANCHA OSHDI?", PM(80, 'Black'), CREAM, a, sw=5); ctr(d, 280, "2025 → 2026", PM(44, 'SemiBold'), GOLD, a, sw=3)
        for i, (nm, v0, v1, gr, col) in enumerate((("KONTRAKT", "16,7", "22,5 MLN", 1.0, RED2), ("O'RTACHA OYLIK", "6,2", "7,3 MLN", .51, (90, 170, 240)))):
            y = 560 + i * 330; aa = fade(S('kon') + i * .6, k1)
            if aa <= 0: continue
            d.text((120, y), nm, font=PM(58, 'Black'), fill=CREAM + (aa,), stroke_width=4, stroke_fill=(10, 12, 18, aa))
            ln = 800 * gr * ease((t - S('kon') - i * .6) / .8)
            d.rounded_rectangle([120, y + 90, 120 + max(30, ln), y + 190], 16, fill=col + (aa,), outline=(255, 255, 255, aa), width=3)
            s_ = f"{v0} → {v1}"; f_ = PM(50, 'Black'); d.text((140, y + 112), s_, font=f_, fill=(255, 255, 255, aa), stroke_width=3, stroke_fill=(10, 12, 18, aa))
        if t > S('tez') - .6: card(d, W / 2, 1250, "KONTRAKT ~2 BARAVAR TEZ QIMMATLADI", S('tez') - .6, t, int(a * clip((t - S('tez') + .6) / .2)), PM(50, 'Black'), **RB)
    # viloyatlar
    r0, r1 = S('tosh') - .2, S('mil') - .15; a = fade(r0, r1)
    if a > 0:
        ctr(d, 170, "KONTRAKT = NECHA OYLIK?", PM(80, 'Black'), CREAM, a, sw=5); ctr(d, 280, "22,5 mln ÷ viloyatdagi o'rtacha oylik", PM(42, 'SemiBold'), GOLD, a, sw=3)
        if t < S('ikki') + .3: card(d, W / 2, 380, "TOSHKENT SH. O'RTACHA OYLIK — 12,3 MLN", S('tosh'), t, fade(S('tosh'), S('ikki') + .3), PM(44, 'Black'), cx=True)
        for i, (n, s_, nm, k) in enumerate(SHOW):
            t0 = S('ikki') - .2 if k == 'tosh' else S(k) - .2; aa = fade(t0, r1)
            if aa <= 0: continue
            y = 1000 + i * 92; hot = k in ('qash', 'surx')
            d.rounded_rectangle([150, y, 930, y + 78], 12, fill=(16, 28, 50, int(aa * .9)), outline=(GOLD if hot else (200, 205, 215)) + (aa,), width=3)
            d.ellipse([168, y + 15, 216, y + 63], fill=tuple(int(c) for c in warm(VAL[n])[::-1]) + (aa,))
            d.text((236, y + 14), nm, font=PM(46, 'Black'), fill=CREAM + (aa,))
            f_ = PM(50, 'Black'); d.text((910 - d.textlength(s_, font=f_), y + 11), s_, font=f_, fill=((255, 225, 120) if hot else CREAM) + (aa,))
        if t > S('tort2') - .2: card(d, W / 2, 1390, "QASHQADARYO: 4,5 OYLIK MAOSH", S('tort2') - .2, t, int(a * clip((t - S('tort2') + .2) / .2)), PM(52, 'Black'), **RB)
    # O'zMU
    e0, e1 = S('mil') - .05, S('siz') - .1; a = fade(e0, e1)
    if a > 0:
        ctr(d, 170, "MILLIY UNIVERSITET", PM(92, 'Black'), CREAM, a, sw=5); ctr(d, 285, "O'zMU · kunduzgi bakalavr · 2026/2027", PM(42, 'SemiBold'), GOLD, a, sw=3)
        if t > S('s81') - .3:
            u = ease((t - S('s81') + .3) / .7); num(f"{8.1 * u:.1f}".replace('.', ',') + " MLN", S('s81') - .3, e1, CREAM, 420, 160)
            ctr(d, 620, "ENG ARZONI", PM(58, 'Black'), GREEN, fade(S('s81'), e1), sw=4)
        if t > S('uch') - .3: card(d, W / 2, 740, "BALL YETMASA: 3 BARAVARGACHA", S('uch') - .3, t, int(a * clip((t - S('uch') + .3) / .2)), PM(54, 'Black'), **RB)
        if t > S('o37') - .2:
            u = ease((t - S('o37') + .2) / .8); num(f"{int(round(37 * u))} MLN", S('o37') - .2, e1, GOLD, 880, 190)
            ctr(d, 1100, "yuristlik, super-kontrakt", PM(44, 'SemiBold'), CREAM, fade(S('o37') + .2, e1), sw=3)
        if t > S('y75') - .3: card(d, W / 2, 1220, "QASHQADARYOLIK UCHUN 7,5 OYLIK", S('y75') - .3, t, int(a * clip((t - S('y75') + .3) / .2)), PM(54, 'Black'), **RB)
    # savol
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 170, "SIZNING VILOYATINGIZDA", PM(80, 'Black'), CREAM, a, sw=5); ctr(d, 285, "KONTRAKT NECHA OYLIK?", PM(88, 'Black'), GOLD, a, sw=5)
        if t > S('izoh') - .3: card(d, W / 2, 1000, "IZOHDA YOZING", S('izoh') - .3, t, int(255 * clip((t - S('izoh') + .3) / .25)), PM(60, 'Black'), cx=True)
        if t > S('obuna') - .2: card(d, W / 2, 1180, "ERTAGA: QOZOG'ISTONGA RUXSATNOMA KERAKMI?", S('obuna') - .2, t, int(255 * clip((t - S('obuna') + .2) / .25)), PM(40, 'Black'), **RB)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: TDYU va O'zMU kontrakt miqdorlari 2026/27 (infoedu.uz, talimxabarlari.uz); oylik — Statistika, yanvar–sentabr 2026", font=PM(18, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 88), "Sentinel-2 cloudless 2024 © EOX · Natural Earth", font=PM(18, 'Medium'), fill=(255, 255, 255, 140))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .85 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi)
        for s, y, f, col in (("NARXLAR #6 · RAQAMLAR ORTIDAGI O'ZBEKISTON", 640, PM(36, 'SemiBold'), GOLD), ("@xu11as", 700, PM(130, 'ExtraBold'), CREAM),
                             ("OBUNA BO'LING", 885, PM(56, 'Black'), GOLD), ("ERTAGA: QOZOG'ISTONGA", 980, PM(52, 'ExtraBold'), CREAM), ("ENDI RUXSATNOMA KERAKMI?", 1045, PM(52, 'ExtraBold'), CREAM)):
            d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=tuple(int(c * k) for c in col))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640), interpolation=cv2.INTER_AREA) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
