#!/usr/bin/env python3
"""Gaz: eksport -> import — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/gaz/'; OUT = D + 'out'; NE = D + 'ne/'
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
K = dict(xit=T('Xitoyga'), endi=T('endi'), sotib=T('sotib'), xul=T('Xullas'), oltm=T('oltmish'), otg=T("O'tgan"), qirq=T('qirq'), buyil=T('Bu'), pul=T('pulga'),
         gaz2=T('sotib', T('pulga')), tort=T("to'rt"), sot=T('Sotib', T("oldik")), bir=T('bir', T('oldik')), bar=T('baravardan'), asos=T('asosan'), ros=T('Rossiya'), tkm=T('Turkmanistondan'),
         eng=T('Eng'), y36=T("o'ttiz", T('Eng')), lek=T('Lekin'), toxt=T("to'xtatilgan"), dek=T('Dekabr'), vil=T('viloyatida'), x32=T("o'ttiz", T('Dekabr')), chek=T('cheklangan'), siz=T('Sizda'), izoh=T('izohda'), saq=T("saqlab"))
K['bar'] = T("To'rt", K['bir'])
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
r = shapefile.Reader(NE + 'ne_10m_admin_1_states_provinces.shp'); fl = [f.name for f in r.fields[1:]]
TV = None
for sr in r.iterShapeRecords():
    d_ = dict(zip(fl, sr.record))
    if d_['adm0_a3'] == 'UZB' and d_['iso_3166_2'] == 'UZ-TO': TV = shape(sr.shape.__geo_interface__)
assert TV is not None
UZP = (64.6, 41.3); CNP = (87.0, 41.5); RUP = (54.0, 52.6); TMP = (59.3, 38.6)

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

# ---------- camera ----------
V_UZ = (64.6, 41.6, 1750, .15)
KEYS = [(0, 72.0, 41.5, 3300, .12), (S('endi') + .2, 71.0, 41.5, 3000, .12), (S('xul') + .9, *V_UZ), (S('pul') - .3, 64.6, 41.4, 1500, .15), (S('pul') + .8, 64.6, 41.4, 2100, .12),
        (S('asos') - .3, 64.6, 41.8, 2300, .12), (S('asos') + 1.0, 60.5, 45.6, 3000, .08), (S('eng') - .3, 60.5, 45.6, 2900, .08), (S('eng') + 1.2, 75.0, 41.0, 3500, .12),
        (S('dek') - .3, 74.0, 41.0, 3300, .12), (S('dek') + 1.6, 69.7, 41.15, 430, .2), (S('siz') - .2, 69.7, 41.15, 390, .2), (S('siz') + 1.4, *V_UZ), (DUR, 64.6, 41.6, 1650, .15)]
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

# ---------- subtitles ----------
NUMS = [(["ikki", "ming", "o'n", "to'qqizinchi", "yilda"], "2019-yilda"), (["oltmish", "milliard"], "60 milliard"), (["qirq", "ikki", "milliard."], "42 milliard."), (["o'n", "oyda"], "10 oyda"),
        (["to'rt", "yuz", "million"], "400 million"), (["bir", "milliard", "sakkiz", "yuz", "million"], "1 milliard 800 million"), (["to'rt", "baravardan"], "4 baravardan"),
        (["ikki", "ming", "o'ttiz", "oltinchi", "yilgacha"], "2036-yilgacha"), (["o'ttiz", "ikki", "mingdan"], "32 mingdan")]
def build_subs():
    out = []; i = 0
    while i < len(WT):
        hit = None
        for seq, rep in NUMS:
            if [x[2].lower() for x in WT[i:i + len(seq)]] == seq: hit = (seq, rep); break
        if hit: out.append([WT[i][0], WT[i + len(hit[0]) - 1][1], hit[1]]); i += len(hit[0]); continue
        out.append(list(WT[i])); i += 1
    lines_, cur = [], []
    for w in out:
        cur.append(w)
        if len(cur) >= 4 or sum(len(x[2]) for x in cur) > 24 or w[2][-1] in '.?!:,': lines_.append(cur); cur = []
    if cur: lines_.append(cur)
    return lines_
SUBS = build_subs()
KEYW = {'xitoyga', 'xitoy', "o'zi", 'sotib', 'kamaydi', 'rossiya', 'turkmanistondan', "to'xtatilgan", "o'zimizga", 'cheklangan', 'bosimi', 'izohda', 'toshkent', 'kerak'}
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

def typed(s, t0, t, cps=26): return s[:max(0, int((t - t0) * cps))]
def title(d, t, t0, big, small, a=255):
    f = PM(88, 'ExtraBold'); d.text((60, 150), typed(big, t0, t, 22), font=f, fill=CREAM + (a,), stroke_width=3, stroke_fill=(10, 12, 18, a // 2))
    if small: d.text((64, 258), typed(small, t0 + .35, t, 32), font=PM(34, 'SemiBold'), fill=GOLD + (a,), stroke_width=2, stroke_fill=(10, 12, 18, a // 2))
def card(d, x, y, s, t0, t, a, f=None, cx=False, bg=NAVY, ol=GOLD, fg=CREAM):
    f = f or PM(42, 'ExtraBold'); tw = d.textlength(s, font=f)
    if cx: x = x - tw / 2 - 22
    d.rounded_rectangle([x, y, x + tw + 44, y + f.size + 26], 10, fill=bg + (int(a * .93),), outline=ol + (a,), width=3)
    d.text((x + 22, y + 9), typed(s, t0, t, 34), font=f, fill=fg + (a,))


def ctr(d, y, s, f, col, a, x=W / 2, sw=0):
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 12, 18, a))
RED2 = (232, 72, 62); GREEN = (70, 190, 120)
VIG = None

def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl, wkm = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def win(t0, t1, r0=.5, r1=.5): return ease((t - t0) / r0) * (1 - ease((t - t1) / r1))
    def tint(geoms, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for g in geoms:
            for p in polys(g): cv2.fillPoly(m, [np.int32(np.clip(Pn(Tx, M, p.exterior.coords) / q, -3000, 3000) * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col; np.maximum(al, mf, out=al)
    glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    BL = (60, 200, 250)
    kTV = win(S('dek') + .3, S('siz') - .1)
    kCN = win(S('xit') - .2, S('xul') - .2) + win(S('eng') + .3, S('dek') - .2)
    tint([GU['CHN']], (50, 50, 205), .48 * kCN)
    kRU = win(S('ros') - .2, S('eng') - .1); kTM = win(S('tkm') - .2, S('eng') - .1)
    tint([GU['RUS']], (50, 50, 205), .5 * kRU); tint([GU['TKM']], (50, 120, 235), .55 * kTM)
    tint([GU['UZB']], BL, (.5 + .05 * math.sin(t * 4)) * (1 - kTV) * ease((t + .4) / .4))
    tint([TV], (50, 50, 225), (.5 + .08 * math.sin(t * 5)) * kTV)
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    outline(GU['UZB'], BL, ease((t + .2) / 1.0) * (1 - .5 * kTV)); outline(TV, (70, 70, 245), kTV, 5)
    def flow(a_, b_, col, t0, t1, bend=.18, broken=False):
        """curved gas pipe with moving dashes + arrow head"""
        k = ease((t - t0) / .9); al_ = clip((t - t0) / .2) * clip((t1 - t) / .3)
        if k <= 0 or al_ <= 0: return
        p0, p1 = P(Tx, M, *a_), P(Tx, M, *b_); v = p1 - p0; nrm = np.array([v[1], -v[0]]) * bend; c = (p0 + p1) / 2 + nrm
        us = np.linspace(0, k, 60)[:, None]; pts = (1 - us) ** 2 * p0 + 2 * us * (1 - us) * c + us ** 2 * p1
        lay = img.copy(); g2 = glow.copy()
        cv2.polylines(lay, [np.int32(pts * 4)], False, (18, 18, 26), 26, cv2.LINE_AA, 2); cv2.polylines(lay, [np.int32(pts * 4)], False, col, 16, cv2.LINE_AA, 2)
        if not broken:
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; x = (t * 150) % 60
            while x < L[-1]:
                pp = [np.interp(x, L, pts[:, j]) for j in (0, 1)]; cv2.circle(lay, tuple(np.int32(np.array(pp) * 4)), 5 * 4, (255, 255, 255), -1, cv2.LINE_AA, 2); x += 60
        e = pts[-1]; dv = pts[-1] - pts[-6]; dv = dv / (np.linalg.norm(dv) + 1e-6); n_ = np.array([-dv[1], dv[0]])
        tri = np.array([e + dv * 46, e - dv * 8 + n_ * 36, e - dv * 8 - n_ * 36]); cv2.fillPoly(lay, [np.int32(tri * 4)], col, cv2.LINE_AA, 2)
        cv2.polylines(g2, [np.int32(pts / 2)], False, col, 12, cv2.LINE_AA)
        cv2.addWeighted(lay, al_, img, 1 - al_, 0, img); cv2.addWeighted(g2, al_, glow, 1 - al_, 0, glow)
        return c * .5 + (p0 + p1) * .25
    GO, RD = (70, 195, 245), (60, 60, 235)
    flow((69.5, 41.5), (82.5, 41.2), GO, .25, S('endi') + .1)                                   # sotardik
    flow((56.0, 51.5), (62.3, 43.6), RD, S('endi') - .05, S('xul') - .1, -.15)                   # sotib olyapmiz
    flow((54.5, 52.4), (61.8, 43.6), RD, S('ros'), S('eng') - .1, -.15)
    flow((58.6, 38.4), (64.2, 40.6), (50, 130, 245), S('tkm'), S('eng') - .1, .22)
    mid = flow((69.5, 41.5), (82.5, 41.2), GO if t < S('lek') + .8 else (120, 120, 125), S('eng') + .5, S('dek') - .1, broken=t > S('lek') + .8)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def fade(t0, t1): return int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    def lab(lo, la, s, t0, t1, f=None, col=CREAM, dy=0):
        a = fade(t0, t1)
        if a > 0: f = f or PM(44, 'ExtraBold'); x, y = P(Tx, M, lo, la); d.text((x - d.textlength(s, font=f) / 2, y - f.size / 2 + dy), s, font=f, fill=col + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a * 2 // 3))
    uzl = "O'ZBEKISTON"
    # hook
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 190, "GAZ SOTARDIK", PM(104, 'Black'), CREAM, int(a * (1 if t < S('endi') else .55)), sw=5)
        a2 = int(a * clip((t - S('endi') + .05) / .2))
        if a2: z = 1.2 - .2 * ease((t - S('endi') + .05) / .3); ctr(d, 320, "ENDI SOTIB OLYAPMIZ", PM(int(82 * z), 'Black'), RED2, a2, sw=5)
        lab(64.0, 41.6, uzl, -.4, h1, PM(38, 'ExtraBold'), dy=0); lab(86.5, 37.6, "XITOY", S('xit') - .2, h1, PM(54, 'Black'), (255, 215, 130))
        lab(62.5, 50.0, "ROSSIYA", S('endi') + .1, h1, PM(46, 'Black'), (255, 200, 190))
    # production bars
    p0, p1 = S('xul') + .1, S('pul') - .35; a = fade(p0, p1)
    if a > 0:
        title(d, t, p0, "QAZIB OLINGAN GAZ", None, a) if False else ctr(d, 170, "QAZIB OLGAN GAZIMIZ", PM(72, 'ExtraBold'), CREAM, a, sw=4)
        ctr(d, 262, "milliard kub metr, bir yilda", PM(36, 'SemiBold'), GOLD, a, sw=3)
        base = 1330; mx = 640
        for cx, yr, v, t0, col in ((320, "2019", 60, S('oltm') - .1, GOLD), (760, "2025", 42, S('qirq') - .1, RED2)):
            u = ease((t - t0) / .7); hgt = mx * v / 60 * u
            if u > 0:
                d.rounded_rectangle([cx - 135, base - hgt, cx + 135, base], 16, fill=col + (int(a * .92),), outline=(255, 255, 255, a), width=3)
                ctr(d, base - hgt - 165, str(round(v * u)), PM(140, 'Black'), CREAM, a, cx, 6)
            at = int(a * clip((t - t0 + .7) / .3)); ctr(d, base + 22, yr, PM(64, 'Black'), CREAM, at, cx, 4)
        if t > S('buyil') - .1: card(d, W / 2, 1440, "2026: YANA KAMAYDI", S('buyil') - .1, t, int(a * clip((t - S('buyil') + .1) / .2)), PM(48, 'Black'), cx=True, bg=(150, 30, 30), ol=(255, 255, 255))
    # money
    m0, m1 = S('pul') - .05, S('asos') - .25; a = fade(m0, m1)
    if a > 0:
        ctr(d, 170, "10 OYDA GAZ PULI", PM(84, 'ExtraBold'), CREAM, a, sw=4); ctr(d, 275, "yanvar–oktabr 2026", PM(36, 'SemiBold'), GOLD, a, sw=3)
        for y, nm, val, w_, t0, col in ((420, "SOTDIK", "400 mln $", 400 / 1820, S('tort') - .1, GREEN), (760, "SOTIB OLDIK", "1 mlrd 800 mln $", 1, S('bir') - .1, RED2)):
            pre = S('gaz2') if y == 420 else S('sot'); aa = int(a * clip((t - pre + .1) / .25)); u = ease((t - t0) / .8)
            if aa:
                d.rounded_rectangle([70, y, W - 70, y + 290], 22, fill=NAVY + (int(aa * .93),), outline=col + (aa,), width=4)
                d.text((110, y + 24), nm, font=PM(46, 'ExtraBold'), fill=CREAM + (aa,))
                if u > 0: d.text((110, y + 84), val, font=PM(96 if y == 420 else 88, 'Black'), fill=col + (int(aa * clip(u * 3)),)); d.rounded_rectangle([110, y + 216, 110 + 34 + (W - 254) * w_ * u, y + 256], 12, fill=col + (aa,))
        if t > S('bar') - .1:
            u = ease((t - S('bar') + .1) / .25); card(d, W / 2, 1150, "4 BARAVARDAN KO'P", 0, 99, int(a * u), PM(int(74 * (1.25 - .25 * u)), 'Black'), cx=True, bg=(150, 30, 30), ol=(255, 255, 255))
    # suppliers
    s0, s1 = S('asos') - .1, S('eng') - .15; a = fade(s0, s1)
    if a > 0:
        ctr(d, 170, "GAZ QAYERDAN", PM(84, 'ExtraBold'), CREAM, a, sw=4); ctr(d, 270, "KELYAPTI?", PM(84, 'ExtraBold'), GOLD, a, sw=4)
        lab(54.5, 54.0, "ROSSIYA", S('ros') - .1, s1, PM(60, 'Black'), (255, 205, 195)); lab(57.5, 37.4, "TURKMANISTON", S('tkm') - .1, s1, PM(46, 'Black'), (255, 225, 180)); lab(65.6, 42.0, uzl, s0, s1, PM(34, 'ExtraBold'))
    # contract
    c0, c1 = S('eng') + .05, S('dek') - .15; a = fade(c0, c1)
    if a > 0:
        ctr(d, 170, "XITOY BILAN SHARTNOMA", PM(66, 'ExtraBold'), CREAM, a, sw=4)
        lab(64.3, 41.6, uzl, c0, c1, PM(34, 'ExtraBold')); lab(88.0, 36.6, "XITOY", c0, c1, PM(60, 'Black'), (255, 215, 130))
        if t > S('y36') - .4:
            u = ease((t - S('y36') + .4) / .3); ctr(d, 265, "2036-YILGACHA", PM(int(108 * (1.2 - .2 * u)), 'Black'), GOLD, int(a * u), sw=5)
        if t > S('lek') + .8 and mid is not None:
            x, y = mid; u = ease((t - S('lek') - .8) / .25); z = 80 * (1.5 - .5 * u); au = int(a * u)
            for sx in (1, -1):
                d.line([x - z * sx, y - z, x + z * sx, y + z], fill=(255, 255, 255, au), width=34); d.line([x - z * sx * .95, y - z * .95, x + z * sx * .95, y + z * .95], fill=RED2 + (au,), width=22)
        if t > S('toxt') - .2: card(d, W / 2, 1330, "NOYABRDAN TO'XTATILDI", S('toxt') - .2, t, int(a * clip((t - S('toxt') + .2) / .2)), PM(58, 'Black'), cx=True, bg=(150, 30, 30), ol=(255, 255, 255))
    # Tashkent region
    d0, d1 = S('dek') + .1, S('siz') - .15; a = fade(d0, d1)
    if a > 0:
        ctr(d, 170, "TOSHKENT VILOYATI", PM(84, 'ExtraBold'), CREAM, a, sw=4); ctr(d, 270, "15-dekabr holati", PM(38, 'SemiBold'), GOLD, a, sw=3)
        if t > S('x32') - .15:
            u = ease((t - S('x32') + .15) / .3); ctr(d, 1120, "32 000+", PM(int(190 * (1.2 - .2 * u)), 'Black'), CREAM, int(a * u), sw=7)
        if t > S('chek') - .9: card(d, W / 2, 1360, "XONADONGA GAZ CHEKLANGAN", S('chek') - .9, t, int(a * clip((t - S('chek') + .9) / .2)), PM(48, 'Black'), cx=True, bg=(150, 30, 30), ol=(255, 255, 255))
    # question
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 180, "SIZDA GAZ BOSIMI", PM(88, 'Black'), CREAM, a, sw=5); ctr(d, 285, "QANDAY?", PM(120, 'Black'), GOLD, a, sw=5)
        for i, (s, col) in enumerate((("YAXSHI", (30, 120, 60)), ("PAST", (170, 110, 20)), ("YO'Q", (170, 30, 30)))):
            u = ease((t - S('siz') - .5 - i * .2) / .3)
            if u > 0: card(d, 215 + i * 325, 470 + 30 * (1 - u), s, 0, 99, int(a * u), PM(50, 'Black'), cx=True, bg=col, ol=(255, 255, 255))
        if t > S('izoh') - .5: card(d, W / 2, 1330, "VILOYATINGIZNI IZOHDA YOZING", S('izoh') - .5, t, int(255 * clip((t - S('izoh') + .5) / .25)), PM(46, 'Black'), cx=True)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: Milliy statistika qo'mitasi, Energetika vazirligi, gazeta.uz", font=PM(20, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 88), "Sentinel-2 cloudless 2024 © EOX · Natural Earth · yo'nalishlar shartli", font=PM(18, 'Medium'), fill=(255, 255, 255, 140))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .85 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi)
        for s, y, f, col in (("GEOPOLITIKA", 700, PM(40, 'SemiBold'), GOLD), ("@xu11as", 765, PM(130, 'ExtraBold'), CREAM), ("OBUNA BO'LING", 950, PM(44, 'ExtraBold'), GOLD)):
            d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=tuple(int(c * k) for c in col))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640), interpolation=cv2.INTER_AREA) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
