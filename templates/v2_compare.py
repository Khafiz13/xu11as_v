#!/usr/bin/env python3
"""Pasport kuchi — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, cv2, numpy as np, shapefile
import os
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_pasport2/'; OUT = D + 'out'; NE = D + 'ne/'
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
K = dict(biz=T('biz'), xul=T('Xullas'), uzb=T("O'zbekiston"), tjk=T('Tojikistonda'), kgz=T("Qirg'izistonda"), qoz=T("Qozog'istonda"), ros=T('Rossiya'))
K['n57'] = T('ellik', K['uzb']); K['n52'] = T('ellik', K['tjk']); K['n59'] = T('ellik', K['kgz']); K['deyarli'] = T('deyarli'); K['n77'] = T('yetmish', K['qoz']); K['b20'] = T('Bizdan', K['qoz']); K['n114'] = T('bir', K['ros'])
K['b2'] = T('Bizdan', K['ros']); K['bir'] = T('Bir', K['b2']); K['n62'] = T('oltmish'); K['endi'] = T('endi'); K['sen'] = T('Sentabrda'); K['bekor'] = T('bekor'); K['siz'] = T('Sizningcha'); K['izoh'] = T('Izohda')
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

# ---------- camera ----------
V_UZ = (64.6, 39.0, 1900, .15); V_TJ = (71.0, 36.2, 1500, .15); V_KG = (74.6, 38.6, 1750, .15); V_KZ = (67.0, 43.0, 3700, .12); V_RU = (88.0, 45.0, 6900, .04)
KEYS = [(0, 67.0, 45.5, 3700, .12), (S('biz') + .1, 66.6, 45.0, 3500, .12), (S('xul') + .3, 67.5, 42.5, 3300, .12), (S('uzb') - .2, 67.5, 42.0, 3100, .12), (S('uzb') + .8, *V_UZ), (S('tjk') - .2, 64.6, 39.0, 1820, .15), (S('tjk') + .7, *V_TJ),
        (S('kgz') - .2, 71.0, 36.2, 1450, .15), (S('kgz') + .7, *V_KG), (S('qoz') - .2, 74.6, 38.6, 1700, .15), (S('qoz') + .8, *V_KZ), (S('ros') - .2, 67.0, 43.0, 3600, .12), (S('ros') + 1.0, *V_RU),
        (S('b2') - .1, 88.0, 45.0, 6800, .04), (S('bir') - .1, 88.0, 45.0, 6700, .04), (S('bir') + .9, 64.6, 41.4, 1900, .15), (S('sen') - .2, 64.6, 41.4, 1750, .15), (S('sen') + .9, 84.0, 24.5, 5200, .1), (S('siz') - .2, 84.0, 24.5, 5100, .1),
        (S('siz') + 1.0, 66.0, 41.6, 2700, .15), (DUR, 66.0, 41.6, 2500, .15)]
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
NUMS = [(["yetmish", "yettita"], "77 ta"), (["yetmish", "yettita!"], "77 ta!"), (["ellik", "yettitasiga?"], "57 tasiga?"), (["ellik", "yettita"], "57 ta"), (["ellik", "yettita."], "57 ta."), (["ellik", "ikkita."], "52 ta."),
        (["ellik", "to'qqizta,"], "59 ta,"), (["yigirmata"], "20 ta"), (["bir", "yuz", "o'n", "to'rtta"], "114 ta"), (["ikki", "baravar"], "2 baravar"), (["oltmish", "ikkita"], "62 ta")]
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
KEYW = {'qozoqlar', 'vizasiz', "o'zbekiston", 'tojikistonda', "qirg'izistonda", "qozog'istonda", 'rossiya', 'tailand', 'bekor', 'izohda', 'eshik'}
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
    if a <= 0: return
    f = f or PM(42, 'ExtraBold'); tw = d.textlength(s, font=f)
    if cx: x = x - tw / 2 - 22
    d.rounded_rectangle([x, y, x + tw + 44, y + f.size + 26], 10, fill=bg + (int(a * .93),), outline=ol + (a,), width=3)
    d.text((x + 22, y + 9), typed(s, t0, t, 34), font=f, fill=fg + (a,))


SERIYA = None  # masalan ("BIZ VA QO'SHNILAR", 1) — seriya qismlarida to'ldiriladi
_OB = D + 'out/obuna.json'  # pipeline/insert_obuna.py yozadi
OBUNA = json.load(open(_OB)) if os.path.exists(_OB) else None
def seriya_layer(d, t, end):
    """tepada seriya belgisi (butun video) + "Obuna bo'lib qo'ying" kartasi (faqat klip paytida)"""
    if SERIYA and t < end:
        s = f"{SERIYA[0]}  ·  {SERIYA[1]}-QISM"; f = PM(34, 'ExtraBold'); w = d.textlength(s, font=f)
        d.rounded_rectangle([W / 2 - w / 2 - 26, 92, W / 2 + w / 2 + 26, 150], 29, fill=GOLD + (255,)); d.text((W / 2 - w / 2, 100), s, font=f, fill=(16, 18, 28, 255))
    if OBUNA and OBUNA[0] - .1 < t < OBUNA[1] + .15:
        k = clip((t - OBUNA[0] + .1) / .22); k = 1 - (1 - k) ** 3; a = int(255 * k * clip((OBUNA[1] + .15 - t) / .15)); y = 850 + 60 * (1 - k)
        if a > 0:
            d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(a * .45))); pls = 1 + .025 * math.sin(t * 14)
            d.rounded_rectangle([W / 2 - 440 * pls, y, W / 2 + 440 * pls, y + 150], 75, fill=(214, 40, 48, a), outline=(255, 255, 255, a), width=5)
            ctr(d, y + 34, "OBUNA BO'LIB QO'YING", PM(62, 'Black'), (255, 255, 255), a)
            if t > OBUNA[0] + 1.65: ctr(d, y + 185, "Sizdan nima ketdi?", PM(66, 'ExtraBold'), GOLD, int(a * clip((t - OBUNA[0] - 1.65) / .2)), sw=5)


def ctr(d, y, s, f, col, a, x=W / 2, sw=0):
    if a <= 0: return  # Pillow 13: alfa=0 shaffof emas
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 12, 18, a))
RED2 = (232, 72, 62); GREEN = (70, 190, 120)
FL = {k: Image.open(D + f'flags/{k}.png').convert('RGB') for k in ('UZB', 'TJK', 'KGZ', 'KAZ', 'RUS', 'THA')}
def flag(im, iso, cx, y, w, a, t):
    """hilpirayotgan bayroq (yumshoq to'lqin)"""
    if a <= 0: return
    f = FL[iso]; h = int(w * f.height / f.width); A = np.asarray(f.resize((w, h), Image.LANCZOS)); pad = 12
    out = np.zeros((h + 2 * pad, w, 4), np.uint8)
    for x in range(w):
        dy = int(round(7 * math.sin(x / w * 6.3 - t * 5) * (x / w))); sh = 1 + .16 * math.cos(x / w * 6.3 - t * 5) * (x / w)
        out[pad + dy:pad + dy + h, x, :3] = np.clip(A[:, x] * sh, 0, 255); out[pad + dy:pad + dy + h, x, 3] = a
    p = Image.fromarray(out); im.paste(p, (int(cx - w / 2), int(y - pad)), p)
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
    RC = (50, 50, 205); kKZ = win(-.5, S('xul') - .1) + win(S('qoz') - .1, S('ros') - .1)
    kTJ = win(S('tjk') - .1, S('kgz') - .1); kKG = win(S('kgz') - .1, S('qoz') - .1); kRU = win(S('ros') - .1, S('bir') - .1); kTH = win(S('sen') + .1, S('siz') - .1)
    for g, k in (('KAZ', kKZ), ('TJK', kTJ), ('KGZ', kKG), ('RUS', kRU), ('THA', kTH)): tint([GU[g]], RC, .5 * k)
    tint([GU['UZB']], BL, (.5 + .05 * math.sin(t * 4)) * ease((t + .4) / .4))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    for g, k in (('KAZ', kKZ), ('TJK', kTJ), ('KGZ', kKG), ('RUS', kRU), ('THA', kTH)): outline(GU[g], (70, 70, 245), k, 4)
    outline(GU['UZB'], BL, ease((t + .2) / 1.0))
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
    mid = flow((66.5, 40.5), (99.5, 17.5), GO if t < S('bekor') - .1 else (120, 120, 125), S('sen') + .5, S('siz') - .1, .2, broken=t > S('bekor') - .1)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def fade(t0, t1): return int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    def lab(lo, la, s, t0, t1, f=None, col=CREAM, dy=0):
        a = fade(t0, t1)
        if a > 0: f = f or PM(44, 'ExtraBold'); x, y = P(Tx, M, lo, la); d.text((x - d.textlength(s, font=f) / 2, y - f.size / 2 + dy), s, font=f, fill=col + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a * 2 // 3))
    uzl = "O'ZBEKISTON"
    def num(s_, t0, t1, col=CREAM, y=1090, n=230):
        a = fade(t0, t1)
        if a > 0: u = ease((t - t0) / .3); ctr(d, y, s_, PM(int(n * (1.2 - .2 * u)), 'Black'), col, a, sw=8)
    RB = dict(cx=True, bg=(150, 30, 30), ol=(255, 255, 255))
    # hook
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 170, "QOZOQLARGA 77 TA", PM(98, 'Black'), CREAM, int(a * (1 if t < S('biz') else .6)), sw=5)
        ctr(d, 285, "DAVLAT VIZASIZ", PM(64, 'ExtraBold'), GOLD, int(a * (1 if t < S('biz') else .6)), sw=4)
        a2 = int(a * clip((t - S('biz') + .05) / .2))
        if a2: z = 1.2 - .2 * ease((t - S('biz') + .05) / .3); ctr(d, 385, "BIZGA FAQAT 57", PM(int(104 * z), 'Black'), RED2, a2, sw=5)
        lab(66.5, 48.6, "QOZOG'ISTON", -.4, h1, PM(56, 'Black'), (255, 205, 195)); lab(64.0, 41.6, uzl, -.4, h1, PM(36, 'ExtraBold'))
        x, y = P(Tx, M, 66.5, 48.6); flag(im, 'KAZ', x, y - 160, 150, a, t)
    # intro
    a = fade(S('xul'), S('uzb') - .1)
    if a > 0:
        ctr(d, 170, "PASPORT KUCHI", PM(104, 'Black'), CREAM, a, sw=5); ctr(d, 290, "qo'shnilar bilan solishtiramiz", PM(42, 'SemiBold'), GOLD, a, sw=3)
        for i, iso in enumerate(('UZB', 'TJK', 'KGZ', 'KAZ', 'RUS')): flag(im, iso, 180 + i * 180, 400, 140, int(a * clip((t - S('xul') - .2 - i * .15) / .2)), t)
    # davlatlar
    def ctry(iso, nm, t0, t1, tn, n_, tc, ctxt, red=True, big=True):
        a = fade(t0, t1)
        if a <= 0: return
        ctr(d, 170, nm, PM(92, 'Black'), CREAM, a, sw=5); ctr(d, 285, "vizasiz boriladigan davlatlar", PM(38, 'SemiBold'), GOLD, a, sw=3); flag(im, iso, W / 2, 370, 190, a, t)
        num(n_, tn - .1, t1)
        if ctxt and t > tc: card(d, W / 2, 1375, ctxt, tc, t, int(a * clip((t - tc) / .2)), PM(56, 'Black'), **(RB if red else dict(cx=True)))
    ctry('UZB', "O'ZBEKISTON", S('uzb') - .05, S('tjk') - .1, S('n57'), "57 ta", S('n57') + 1.2, "OLDINDAN VIZASIZ", False)
    ctry('TJK', "TOJIKISTON", S('tjk') - .05, S('kgz') - .1, S('n52'), "52 ta", S('n52') + .3, "BIZDAN 5 TA KAM", False)
    ctry('KGZ', "QIRG'IZISTON", S('kgz') - .05, S('qoz') - .1, S('n59'), "59 ta", S('deyarli') - .1, "DEYARLI TENG", False)
    ctry('KAZ', "QOZOG'ISTON", S('qoz') - .05, S('ros') - .1, S('n77'), "77 ta", S('b20') - .1, "BIZDAN 20 TA KO'P")
    ctry('RUS', "ROSSIYA", S('ros') - .05, S('b2') - .15, S('n114'), "114 ta", 999, None)
    def bars(items, p0, p1, mx, vmax):
        a = fade(p0, p1); base = 1310
        for cx, yr, v, t0, col, iso in items:
            u = ease((t - t0) / .6); hgt = mx * v / vmax * u
            if a > 0 and u > 0:
                d.rounded_rectangle([cx - 135, base - hgt, cx + 135, base], 16, fill=col + (int(a * .92),), outline=(255, 255, 255, a), width=3); ctr(d, base - hgt - 165, str(round(v * u)), PM(140, 'Black'), CREAM, a, cx, 6)
            at_ = int(a * clip((t - p0) / .3)); ctr(d, base + 18, yr, PM(48, 'Black'), CREAM, at_, cx, 4)
            if iso: flag(im, iso, cx, base - 130, 130, int(a * clip(u * 2 - 1)), t)
    b0, b1 = S('b2') - .05, S('bir') - .1; a = fade(b0, b1)
    if a > 0:
        ctr(d, 170, "BIZDAN 2 BARAVAR", PM(94, 'Black'), CREAM, a, sw=5); ctr(d, 285, "KO'P", PM(94, 'Black'), RED2, a, sw=5)
        bars(((320, "O'ZBEKISTON", 57, b0 - .2, GOLD, 'UZB'), (760, "ROSSIYA", 114, b0, RED2, 'RUS')), b0, b1, 680, 114)
    y0, y1 = S('bir') - .05, S('sen') - .1; a = fade(y0, y1)
    if a > 0:
        ctr(d, 170, "PASPORTIMIZ", PM(92, 'Black'), CREAM, a, sw=5); ctr(d, 285, "KUCHSIZLANDI", PM(92, 'Black'), RED2, a, sw=5)
        bars(((320, "BIR YIL OLDIN", 62, S('n62') - .1, GOLD, None), (760, "HOZIR", 57, S('endi') - .1, RED2, None)), y0, y1, 620, 62)
        if t > S('endi') + .5: card(d, W / 2, 1420, "5 TA DAVLAT KAMAYDI", S('endi') + .5, t, int(a * clip((t - S('endi') - .5) / .2)), PM(50, 'Black'), **RB)
    # Tailand
    c0, c1 = S('sen') - .05, S('siz') - .1; a = fade(c0, c1)
    if a > 0:
        ctr(d, 170, "TAILAND HAM", PM(98, 'Black'), CREAM, a, sw=5); ctr(d, 285, "VIZASIZNI BEKOR QILDI", PM(76, 'Black'), RED2, a, sw=5)
        lab(63.8, 41.4, uzl, c0, c1, PM(34, 'ExtraBold')); lab(101.0, 9.2, "TAILAND", c0 + .3, c1, PM(54, 'Black'), (255, 205, 195))
        x, y = P(Tx, M, 101.0, 9.2); flag(im, 'THA', x - 235, y - 25, 130, int(a * clip((t - c0 - .3) / .2)), t)
        if t > S('bekor') - .1 and mid is not None:
            x, y = mid; u = ease((t - S('bekor') + .1) / .25); z = 80 * (1.5 - .5 * u); au = int(a * u)
            for sx in (1, -1): d.line([x - z * sx, y - z, x + z * sx, y + z], fill=(255, 255, 255, au), width=34); d.line([x - z * sx * .95, y - z * .95, x + z * sx * .95, y + z * .95], fill=RED2 + (au,), width=22)
        if t > S('sen') + .9: card(d, W / 2, 1420, "15-SENTABR 2026 DAN", S('sen') + .9, t, int(a * clip((t - S('sen') - .9) / .2)), PM(54, 'Black'), **RB)
    # savol
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 170, "QAYSI DAVLAT ESHIK", PM(88, 'Black'), CREAM, a, sw=5); ctr(d, 280, "OCHISHI KERAK?", PM(100, 'Black'), GOLD, a, sw=5)
        for i, (s, col) in enumerate((("KOREYA", (30, 120, 60)), ("YEVROPA", (30, 70, 140)), ("AQSH", (170, 30, 30)))):
            u = ease((t - S('siz') - .5 - i * .2) / .3)
            if u > 0: card(d, 205 + i * 335, 450 + 30 * (1 - u), s, 0, 99, int(a * u), PM(48, 'Black'), cx=True, bg=col, ol=(255, 255, 255))
        x, y = P(Tx, M, 64.0, 41.6); flag(im, 'UZB', x, y - 40, 170, a, t)
        if t > S('izoh') - .2: card(d, W / 2, 1375, "IZOHDA YOZING", S('izoh') - .2, t, int(255 * clip((t - S('izoh') + .2) / .25)), PM(56, 'Black'), cx=True)
    seriya_layer(d, t, END0)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: Henley Passport Index, oktabr 2026 (spot.uz, kun.uz, snob.ru) · daryo.uz", font=PM(20, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 88), "Sentinel-2 cloudless 2024 © EOX · Natural Earth · yo'nalish shartli", font=PM(18, 'Medium'), fill=(255, 255, 255, 140))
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
