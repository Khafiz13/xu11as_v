#!/usr/bin/env python3
"""Go'sht — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_gosht/'; OUT = D + 'out'; NE = D + 'ne/'
INT = '/usr/share/fonts/opentype/inter/'
def PM(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))
CREAM = (246, 238, 224); GOLD = (226, 186, 98); NAVY = (16, 28, 50); REDR = (200, 48, 44)

# ---------- words ----------
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 1.8, 2); END0 = VEND + .3
K = dict(bar=T('baribir'), xul=T('Xullas'), s132=T('yuz'), hin=T('Hindistondan', 8), s56=T('ellik'), bel=T('Belarus'), s32=T("o'ttiz", 13), besh=T('Besh'), yet=T('yetti', 15),
         lek=T('Lekin'), otg=T("O'tgan"), s86=T('sakson'), hoz=T('Hozir'), s126=T('yigirma', 24), qoy=T("Qo'y"), s90=T("to'qson", 26), s138=T('sakkiz', 27), eng=T('Eng', 29), tosh=T('Toshkent'),
         t138=T('sakkiz', 32), arz=T('arzoni'), qq=T("Qoraqalpog'istonda"), s115=T("o'n", 35), tov=T('Tovuq'), dey=T('deyarli', 36), s29=T("to'qqiz", 38), s32b=T("o'ttiz", 39), siz=T('Sizda'), izoh=T('izohda'), saq=T('Saqlab'))
S = K.__getitem__
# ---------- geodata ----------
r = shapefile.Reader(NE + 'ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
G = {}
for sr in r.iterShapeRecords():
    d_ = dict(zip(fl, sr.record)); g = shape(sr.shape.__geo_interface__)
    if g.bounds[0] > 150 or g.bounds[3] < 0 or g.bounds[2] < 10: continue
    G.setdefault(d_['ADM0_A3'], []).append(g.intersection(box(0, 0, 179, 80)).simplify(.01))
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
G.pop("KAB", None)
GU = {k: unary_union(v) for k, v in G.items()}
# ---------- textures ----------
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
    base = vivid(Tx.img); lw = 2
    for code, ps in G.items():
        for p in ps:
            for q in polys(p): cv2.polylines(base, [np.int32(Tx.pts(q.exterior.coords) * 4)], True, (225, 232, 240), lw, cv2.LINE_AA, 2)
    pyr = [base]
    for _ in range(2): pyr.append(cv2.pyrDown(pyr[-1]))
    return pyr
CA = Tex('wide'); NV = Tex('uz'); PY = {'CA': build(CA), 'NV': build(NV)}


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
WIDE = (55.5, 37, 6000, .05)
KEYS = [(0, 66, 33, 3900, .05), (S('xul') - .2, 66, 33, 3900, .05), (S('bel') - .4, *WIDE), (S('besh') - .2, *WIDE), (S('lek') - .1, 63.5, 39, 2600, .1),
        (S('eng') - .4, *V0), (S('tov') - .3, *V0), (S('siz') - .2, 64.3, 41.0, 1500, .15), (DUR, 64.3, 41.0, 1420, .15)]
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
    src, wb = corners(NV, lon, lat, wkm, tilt); Tx, key = NV, 'NV'
    if src[:, 0].min() < 0 or src[:, 1].min() < 0 or src[:, 0].max() > NV.w or src[:, 1].max() > NV.h:
        src, wb = corners(CA, lon, lat, wkm, tilt); Tx, key = CA, 'CA'
    M = cv2.getPerspectiveTransform(src, np.float32([[0, 0], [W, 0], [W, H], [0, H]]))
    scale = W / wb; lvl = 0 if scale > .55 else 1 if scale > .28 else 2
    return Tx, key, M, lvl, wkm
def P(Tx, M, lon, lat): return cv2.perspectiveTransform(np.float32([[Tx.px(lon, lat)]]), M)[0, 0]
def Pn(Tx, M, coords): return cv2.perspectiveTransform(Tx.pts(coords)[None], M)[0]

def typed(s, t0, t, cps=26): return s[:max(0, int((t - t0) * cps))]
def title(d, t, t0, big, small, a=255):
    f = PM(88, 'ExtraBold'); d.text((60, 150), typed(big, t0, t, 22), font=f, fill=CREAM + (a,), stroke_width=3, stroke_fill=(10, 12, 18, a // 2))
    if small: d.text((64, 258), typed(small, t0 + .35, t, 32), font=PM(34, 'SemiBold'), fill=GOLD + (a,), stroke_width=2, stroke_fill=(10, 12, 18, a // 2))
def card(d, x, y, s, t0, t, a, f=None, cx=False, bg=NAVY, ol=GOLD, fg=CREAM):
    if a <= 0: return
    f = f or PM(42, 'ExtraBold'); tw = d.textlength(s, font=f)
    if cx: x = x - tw / 2 - 22
    d.rounded_rectangle([x, y, x + tw + 44, y + f.size + 26], 10, fill=bg + (int(a * .93),), outline=ol + (a,), width=3)
    d.text((x + 22, y + 9), typed(s, t0, t, 34), font=f, fill=fg + (a,))


def ctr(d, y, s, f, col, a, x=W / 2, sw=0):
    if a <= 0: return
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 12, 18, a))
RED2 = (232, 72, 62); GREEN = (70, 190, 120)
FL = {k: Image.open(D + f'flags/{k}.png').convert('RGB') for k in ('UZB', 'IND', 'BLR', 'KAZ')}
def flag(im, iso, cx, y, w, a, t):
    """hilpirayotgan bayroq (yumshoq to'lqin)"""
    if a <= 0: return
    f = FL[iso]; h = int(w * f.height / f.width); A = np.asarray(f.resize((w, h), Image.LANCZOS)); pad = 12
    out = np.zeros((h + 2 * pad, w, 4), np.uint8)
    for x in range(w):
        dy = int(round(7 * math.sin(x / w * 6.3 - t * 5) * (x / w))); sh = 1 + .16 * math.cos(x / w * 6.3 - t * 5) * (x / w)
        out[pad + dy:pad + dy + h, x, :3] = np.clip(A[:, x] * sh, 0, 255); out[pad + dy:pad + dy + h, x, 3] = a
    p = Image.fromarray(out); im.paste(p, (int(cx - w / 2), int(y - pad)), p)
# ---------- subtitles ----------
NUMS = [(["to'qqiz","oyda"],"9 oyda"),(["yuz","o'ttiz","ikki","ming","tonna"],"132 ming tonna"),(["ellik","olti","ming","tonna."],"56 ming tonna."),(["o'ttiz","ikki","ming","tonnadan."],"32 ming tonnadan."),
 (["besh","yilda"],"5 yilda"),(["yetti","baravardan"],"7 baravardan"),(["bir","kilo"],"1 kilo"),(["sakson","olti","ming","so'm"],"86 ming so'm"),(["yuz","yigirma","olti","ming!"],"126 ming!"),
 (["to'qson","mingdan"],"90 mingdan"),(["yuz","o'ttiz","sakkiz","mingga"],"138 mingga"),(["yuz","o'ttiz","sakkiz","ming."],"138 ming."),(["yuz","o'n","besh","ming."],"115 ming."),
 (["yigirma","to'qqiz","mingdan"],"29 mingdan"),(["o'ttiz","ikki","mingga."],"32 mingga.")]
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
KEYW = {"go'shtni",'hindistondan','baribir','oshyapti','hindistondan:','importi','narx-chi','hozir','qimmati','arzoni','tovuq','deyarli','joyida:','izohda','viloyatingizni',"go'sht"}
SUBF = PM(52, 'ExtraBold')
def subtitle(d, t):
    if t >= END0: return
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .3: line = L
    if not line: return
    words = [(w[2], w[2].lower() in KEYW or clean(w[2]) in KEYW or any(ch.isdigit() for ch in w[2])) for w in line]
    sp = d.textlength(' ', font=SUBF); tw = sum(d.textlength(w, font=SUBF) for w, _ in words) + sp * (len(words) - 1)
    total = sum(len(w) + 1 for w, _ in words); n = int(total * clip((t - line[0][0] + .05) / .55)); c = 0; x = W / 2 - tw / 2; y = 1560
    for w, hl in words:
        vis = w[:max(0, n - c)]; c += len(w) + 1
        if vis: d.text((x, y), vis, font=SUBF, fill=GOLD if hl else (255, 252, 245), stroke_width=4, stroke_fill=(8, 10, 18))
        x += d.textlength(w, font=SUBF) + sp

VIG = None
GREEN = (80, 200, 120); BLUEC = (90, 170, 255)
TASH = (69.28, 41.31)
ORIG = {'IND': (77.5, 23.5), 'BLR': (28.0, 53.6), 'KAZ': (71.4, 49.5)}
PRICE = {'TashCity': 138, 'Surkhandarya': 133, 'Jizzakh': 129, 'Samarkand': 128, 'Kashkadarya': 128, 'Andijon': 128, 'Ferghana': 126, 'Tashkent': 125, 'Khorezm': 125,
         'Sirdaryo': 125, 'Bukhoro': 122, 'Navoi': 122, 'Namangan': 122, 'Karakalpakstan': 115}
LABPOS = {'TashCity': (68.9, 41.55), 'Tashkent': (70.5, 41.95), 'Andijon': (72.75, 40.8), 'Namangan': (71.0, 41.3), 'Ferghana': (71.7, 40.1), 'Sirdaryo': (68.35, 40.45),
          'Jizzakh': (67.4, 40.0), 'Khorezm': (60.9, 41.45), 'Karakalpakstan': (59.3, 43.6), 'Navoi': (64.0, 42.0), 'Bukhoro': (63.6, 39.9), 'Samarkand': (66.4, 39.75),
          'Kashkadarya': (66.0, 38.7), 'Surkhandarya': (67.45, 37.95)}
def warm(v):
    u = (v - 115) / (138 - 115); u = clip(u)
    a = np.array([40, 200, 250]); b = np.array([20, 120, 240]); c = np.array([30, 30, 190])
    return tuple(int(x) for x in (a + (b - a) * u * 2 if u < .5 else b + (c - b) * (u - .5) * 2))
def bez(p0, p1, n=60):
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; c = (mx - dy * .25, my + dx * .25)
    s = np.linspace(0, 1, n)[:, None]; return (1 - s) ** 2 * np.array(p0) + 2 * (1 - s) * s * np.array(c) + s ** 2 * np.array(p1)
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl, wkm = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    def win(t0, t1, r0=.5, r1=.5): return ease((t - t0) / r0) * (1 - ease((t - t1) / r1))
    dim = .35 * (1 - ease((t - S('xul')) / .5)) + .55 * win(S('besh') - .2, S('eng') - .3) + .55 * win(S('tov') - .2, END0 + 3)
    img = (img * (1 - dim)).astype(np.uint8)
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def tint(geoms, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for g in geoms:
            for p in polys(g): cv2.fillPoly(m, [np.int32(np.clip(Pn(Tx, M, p.exterior.coords) / q, -3000, 3000) * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col; np.maximum(al, mf, out=al)
    glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    BL = (60, 200, 250); RC = (50, 50, 205); OR = (40, 140, 240)
    kP = win(S('eng') - .3, S('tov') - .2)
    tint([GU['UZB']], BL, (.4 + .05 * math.sin(t * 4)) * ease((t + .4) / .4) * (1 - kP))
    tint([GU['IND']], RC, .5 * win(-.3, S('besh') - .2) * (.85 + .15 * math.sin(t * 5)))
    kO = win(S('bel') - .2, S('besh') - .2); tint([GU['BLR'], GU['KAZ']], OR, .45 * kO)
    if kP > 0:
        for n, v in PRICE.items():
            if n in REG: tint([REG[n]], warm(v), .62 * kP * clip((t - S('eng') + .3 - (138 - v) * .02) / .3))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    if kP > 0:
        for n in PRICE: outline(REG[n], (215, 225, 240), kP, 2)
    outline(GU['UZB'], BL, ease((t + .2) / 1.0))
    if win(S('tosh') - .1, S('arz') - .1) > 0: outline(REG['TashCity'], (255, 255, 255), win(S('tosh') - .1, S('arz') - .1), 5)
    if win(S('qq') - .1, S('tov') - .2) > 0: outline(REG['Karakalpakstan'], (255, 255, 255), win(S('qq') - .1, S('tov') - .2), 5)
    # routes
    def route(iso, t0, t1, col, wd):
        k = ease((t - t0) / 1.1); a = 1 - ease((t - t1) / .4)
        if k <= 0 or a <= 0: return
        pts = Pn(Tx, M, bez(ORIG[iso], TASH)); n = max(2, int(len(pts) * k)); c = tuple(int(x * a) for x in col)
        cv2.polylines(img, [np.int32(pts[:n] * 4)], False, c, wd, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, c, wd + 3, cv2.LINE_AA)
        ph = (t * .45) % 1; j = int(ph * (len(pts) - 1))
        if k >= 1: cv2.circle(img, tuple(np.int32(pts[j] * 4)), 13 * 4, (255, 255, 255), -1, cv2.LINE_AA, 2); cv2.circle(img, tuple(np.int32(pts[j] * 4)), 8 * 4, col, -1, cv2.LINE_AA, 2)
    route('IND', .3, S('besh') - .3, (60, 60, 235), 9)
    route('BLR', S('bel') - .1, S('besh') - .3, (40, 150, 245), 6)
    route('KAZ', S('bel') + .3, S('besh') - .3, (40, 150, 245), 6)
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
    def bars(items, p0, p1, mx, vmax, w2=135, fs=130):
        a = fade(p0, p1); base = 1330
        for cx, yr, v, t0, col in items:
            u = ease((t - t0) / .6); hgt = mx * v / vmax * u
            if a > 0 and u > 0:
                d.rounded_rectangle([cx - w2, base - hgt, cx + w2, base], 16, fill=col + (int(a * .92),), outline=(255, 255, 255, a), width=3); ctr(d, base - hgt - fs - 25, str(round(v * u)), PM(fs, 'Black'), CREAM, a, cx, 6)
            at_ = int(a * clip((t - p0) / .3)); ctr(d, base + 18, yr, PM(40, 'Black'), CREAM, at_, cx, 4)
    def hbars(rows, p0, p1, vmax):
        for i, (iso, nm, v, t0, col) in enumerate(rows):
            a = fade(t0, p1)
            if a <= 0: continue
            y = 1150 + i * 112; u = ease((t - t0) / .6); wbar = 520 * v / vmax * u
            flag(im, iso, 110, y - 4, 96, a, t); d = ImageDraw.Draw(im, 'RGBA')
            d.text((175, y - 6), nm, font=PM(40, 'Black'), fill=CREAM + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a))
            d.rounded_rectangle([175, y + 46, 175 + max(8, wbar), y + 86], 10, fill=col + (int(a * .95),), outline=(255, 255, 255, a), width=2)
            d.text((190 + wbar, y + 34), f"{round(v * u)} ming t", font=PM(48, 'Black'), fill=CREAM + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a))
    # HOOK
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 170, "HINDISTONDAN GO'SHT", PM(80, 'Black'), CREAM, a, sw=5)
        a2 = int(a * clip((t - S('bar') + .05) / .2))
        if a2: z = 1.2 - .2 * ease((t - S('bar') + .05) / .3); ctr(d, 290, "NARXI BARIBIR OSHYAPTI", PM(int(76 * z), 'Black'), RED2, a2, sw=5)
        lab(77.5, 22.5, "HINDISTON", -.2, h1, PM(54, 'Black'), RED2); lab(64.5, 41.5, "O'ZBEKISTON", .3, h1, PM(48, 'Black'))
    # import
    p0, p1 = S('xul'), S('besh') - .1; a = fade(p0, p1)
    if a > 0:
        ctr(d, 170, "9 OYDA IMPORT", PM(100, 'Black'), CREAM, a, sw=5); ctr(d, 285, "mol go'shti, 2026-yil yanvar-sentabr", PM(40, 'SemiBold'), GOLD, a, sw=3)
        if t > S('s132') - .2: card(d, W / 2, 360, "132 MING TONNA", S('s132') - .2, t, int(a * clip((t - S('s132') + .2) / .2)), PM(72, 'Black'), cx=True)
        lab(77.5, 22.5, "HINDISTON", S('hin') - .2, p1, PM(50, 'Black'), RED2)
        lab(28, 52.0, "BELARUS", S('bel') - .1, p1, PM(44, 'Black'), (255, 170, 70)); lab(70, 47.6, "QOZOG'ISTON", S('bel') + .3, p1, PM(44, 'Black'), (255, 170, 70))
        hbars((('IND', "HINDISTON", 56, S('s56') - .3, (220, 60, 50)), ('BLR', "BELARUS", 32, S('s32') - .3, (240, 150, 50)), ('KAZ', "QOZOG'ISTON", 32, S('s32') - .1, (240, 150, 50))), p0, p1, 56)
    # 7x
    b0, b1 = S('besh') - .05, S('lek') - .1; a = fade(b0, b1)
    if a > 0:
        ctr(d, 170, "5 YILDA", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 300, "mol go'shti importi", PM(48, 'SemiBold'), GOLD, a, sw=3)
        num("7", S('yet') - .3, b1, GOLD, 620, 420)
        if t > S('yet'): card(d, W / 2, 1180, "BARAVARDAN KO'P OSHDI", S('yet'), t, int(a * clip((t - S('yet')) / .2)), PM(56, 'Black'), **RB)
    # narx
    n0, n1 = S('lek') - .05, S('eng') - .15; a = fade(n0, n1)
    if a > 0:
        ctr(d, 170, "LEKIN NARX-CHI?", PM(100, 'Black'), RED2, a, sw=5); ctr(d, 285, "1 kg, o'rtacha, ming so'm", PM(42, 'SemiBold'), GOLD, a, sw=3)
        bars(((180, "2025 YAN", 86, S('s86') - .4, (120, 130, 150)), (420, "HOZIR", 126, S('s126') - .4, RED2)), S('otg') - .2, n1, 640, 138, 105, 100)
        bars(((660, "2025 YAN", 90, S('s90') - .4, (120, 130, 150)), (900, "HOZIR", 138, S('s138') - .4, RED2)), S('qoy') - .2, n1, 640, 138, 105, 100)
        ctr(d, 1400, "MOL", PM(52, 'Black'), CREAM, fade(S('otg') - .2, n1), 300, 4); ctr(d, 1400, "QO'Y", PM(52, 'Black'), CREAM, fade(S('qoy') - .2, n1), 780, 4)
        if t > S('s126') + .4 and t < S('qoy'): card(d, W / 2, 380, "+40 MING SO'M", S('s126') + .4, t, int(a * clip((t - S('s126') - .4) / .2)), PM(56, 'Black'), **RB)
        if t > S('s138') + .3: card(d, W / 2, 380, "+48 MING SO'M", S('s138') + .3, t, int(a * clip((t - S('s138') - .3) / .2)), PM(56, 'Black'), **RB)
    # viloyatlar
    r0, r1 = S('eng') - .2, S('tov') - .15; a = fade(r0, r1)
    if a > 0:
        ctr(d, 170, "1 KG MOL GO'SHTI", PM(96, 'Black'), CREAM, a, sw=5); ctr(d, 285, "viloyatlar, ming so'm · 2-dekabr", PM(42, 'SemiBold'), GOLD, a, sw=3)
        for i, (n, v) in enumerate(sorted(PRICE.items(), key=lambda x: -x[1])):
            big = (n == 'TashCity' and t > S('tosh') - .1 and t < S('arz')) or (n == 'Karakalpakstan' and t > S('qq') - .1)
            lab(*LABPOS[n], str(v), r0 + .3 + i * .06, r1, PM(72 if big else (34 if n in ('TashCity','Tashkent','Andijon','Namangan','Ferghana','Sirdaryo') else 40), 'Black'), (255, 225, 120) if big else CREAM)
        if t > S('tosh') - .1: card(d, W / 2, 380, "ENG QIMMAT: TOSHKENT SH. 138", S('tosh') - .1, t, int(a * clip((t - S('tosh') + .1) / .2)), PM(46, 'Black'), **RB)
        if t > S('qq') - .1: card(d, W / 2, 1380, "ENG ARZON: QORAQALPOG'ISTON 115", S('qq') - .1, t, int(a * clip((t - S('qq') + .1) / .2)), PM(44, 'Black'), **GB)
    # tovuq
    k0, k1 = S('tov') - .05, S('siz') - .1; a = fade(k0, k1)
    if a > 0:
        ctr(d, 170, "TOVUQ-CHI?", PM(110, 'Black'), CREAM, a, sw=5)
        at = int(a * clip((t - S('dey') + .1) / .2)); ctr(d, 290, "DEYARLI JOYIDA", PM(90, 'Black'), GREEN, at, sw=5)
        bars(((320, "2025 YAN", 29, S('s29') - .4, (120, 130, 150)), (760, "HOZIR", 32, S('s32b') - .4, GREEN)), k0, k1, 640, 138)
        ctr(d, 1420, "1 kg tovuq, ming so'm", PM(44, 'SemiBold'), GOLD, a, sw=3)
    # savol
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 170, "SIZDA 1 KG GO'SHT", PM(92, 'Black'), CREAM, a, sw=5); ctr(d, 285, "NECHA PUL?", PM(110, 'Black'), GOLD, a, sw=5)
        if t > S('izoh') - .4: card(d, W / 2, 1360, "VILOYATINGIZNI IZOHDA YOZING", S('izoh') - .4, t, int(255 * clip((t - S('izoh') + .4) / .25)), PM(46, 'Black'), cx=True)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: Milliy statistika qo'mitasi, Raqobat markazi (spot.uz 24.11.2026) · MB Narx tahlili (kun.uz 21.12.2026)", font=PM(18, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 88), "Sentinel-2 cloudless 2024 © EOX · Natural Earth", font=PM(18, 'Medium'), fill=(255, 255, 255, 140))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .85 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi)
        for s, y, f, col in (("RAQAMLAR ORTIDAGI O'ZBEKISTON", 700, PM(40, 'SemiBold'), GOLD), ("@xu11as", 765, PM(130, 'ExtraBold'), CREAM), ("OBUNA BO'LING", 950, PM(44, 'ExtraBold'), GOLD)):
            d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=tuple(int(c * k) for c in col))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640), interpolation=cv2.INTER_AREA) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
