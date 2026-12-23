#!/usr/bin/env python3
"""Davlat qarzi — Version 2 (vivid satellite, region overlays, navy/gold cards). Base: episodes/2026-12-20-gaz-import."""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/qarz/'; OUT = D + 'out'; NE = D + 'ne/'
INT = '/usr/share/fonts/opentype/inter/'
def PM(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))
CREAM = (246, 238, 224); GOLD = (226, 186, 98); NAVY = (16, 28, 50); REDR = (200, 48, 44)
RED2 = (232, 72, 62); GREEN = (70, 190, 120); DRED = (150, 30, 30); WHITE = (255, 255, 255)

# ---------- words ----------
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 1.8, 2); END0 = VEND + .3
K = dict(nega=T('Nega'), ming1=T('ming'), xul=T('Xullas'), y21=T('yigirma'), uch=T('uch'), bu=T('Bu'), qirq=T('qirq'), ikki2=T('ikki', T('million!')),
         shu=T('Shu'), ming2=T('ming', T('Shu')), besh=T('Besh'), olti=T('olti'), kim=T('Kimdan'), jahon=T('Jahon'), toqq=T("to'qqiz", T('Jahon')),
         osiyo=T('Osiyo'), sakk=T('sakkiz', T('Osiyo')), dav=T('Davlatlar'), xit=T('Xitoy'), tort=T("to'rt", T('Xitoy')), yap=T('Yaponiya'), uch2=T('uch', T('Yaponiya')),
         engq=T("qizig'i"), yarm=T('yarmidan'), y21b=T('yigirma', T("qizig'i")), byu=T('byudjetni'), siz=T('Sizningcha'), yol=T("yo'l"), bol=T('bolalarimizga'),
         izoh=T('Izohda'), saq=T('Saqlab'))
S = K.__getitem__

# ---------- geodata ----------
r = shapefile.Reader(NE + 'ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
G = {}
for sr in r.iterShapeRecords():
    d_ = dict(zip(fl, sr.record)); g = shape(sr.shape.__geo_interface__)
    if g.bounds[0] > 160 or g.bounds[3] < -5 or g.bounds[2] < 20: continue
    G.setdefault(d_['ADM0_A3'], []).append(g.intersection(box(20, -5, 160, 78)).simplify(.01))
def polys(g): return [p for p in (g.geoms if hasattr(g, 'geoms') else [g]) if p.geom_type == 'Polygon']
G.pop("KAB", None)
GU = {k: unary_union(v) for k, v in G.items()}
UZP = (64.6, 41.3); CNP = (104.0, 34.0); JPP = (138.5, 36.3)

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
KEYS = [(0, 66.0, 41.4, 2600, .12), (S('xul') + .6, *V_UZ), (S('shu') - .3, 64.8, 41.5, 1650, .15), (S('shu') + 1.0, 66.5, 41.3, 1250, .16),
        (S('kim') - .3, 66.5, 41.3, 1300, .16), (S('kim') + 1.0, 64.6, 41.5, 2300, .12), (S('dav') - .2, 64.6, 41.5, 2400, .12),
        (S('xit') + .4, 86.0, 39.5, 3600, .10), (S('yap') - .3, 88.0, 39.0, 3700, .10), (S('yap') + .8, 121.0, 37.0, 3800, .10),
        (S('engq') - .5, 121.5, 37.0, 3700, .10), (S('engq') + 1.1, *V_UZ), (S('siz') - .2, 64.6, 41.5, 1600, .15), (DUR, 64.6, 41.6, 1650, .15)]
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
NUMS = [(["ming", "ikki", "yuz", "dollardan"], "1 200 dollardan"), (["ikki", "ming", "yigirma", "birinchi", "yil"], "2021-yil"), (["yigirma", "uch", "milliard"], "23 milliard"),
        (["birinchi", "oktabrda"], "1-oktabrda"), (["qirq", "sakkiz", "milliard", "to'qqiz", "yuz", "million!"], "48 milliard 900 million!"), (["ikki", "baravardan"], "2 baravardan"),
        (["besh", "kishilik"], "5 kishilik"), (["olti", "ming", "dollardan"], "6 000 dollardan"), (["to'qqiz", "milliard."], "9 milliard."), (["sakkiz", "milliard."], "8 milliard."),
        (["to'rt", "milliard."], "4 milliard."), (["uch", "milliard."], "3 milliard."), (["yigirma", "bir", "milliard,"], "21 milliard,")]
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
KEYW = {'qarzi', 'qarz', 'qarzni', 'qarzning', 'xitoy', 'yaponiya', 'jahon', 'osiyo', 'bankidan', 'oilaga', 'odamga', 'byudjetni', 'bolalarimizga', 'izohda', "o'zbekistonlik", 'ortiq'}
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
def card(d, x, y, s, t0, t, a, f=None, cx=False, bg=NAVY, ol=GOLD, fg=CREAM):
    f = f or PM(42, 'ExtraBold'); tw = d.textlength(s, font=f)
    if cx: x = x - tw / 2 - 22
    d.rounded_rectangle([x, y, x + tw + 44, y + f.size + 26], 10, fill=bg + (int(a * .93),), outline=ol + (a,), width=3)
    d.text((x + 22, y + 9), typed(s, t0, t, 34), font=f, fill=fg + (a,))
def ctr(d, y, s, f, col, a, x=W / 2, sw=0):
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 12, 18, a))
def person(d, x, y, s, col, a):
    d.ellipse([x - 22 * s, y, x + 22 * s, y + 44 * s], fill=col + (a,), outline=(10, 12, 18, a), width=3)
    d.rounded_rectangle([x - 34 * s, y + 52 * s, x + 34 * s, y + 140 * s], int(26 * s), fill=col + (a,), outline=(10, 12, 18, a), width=3)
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
    BL = (60, 200, 250); RD = (50, 50, 215)
    kCN = win(S('xit') - .3, S('engq') - .2); kJP = win(S('yap') - .2, S('engq') - .2)
    tint([GU['CHN']], (50, 50, 205), .5 * kCN); tint([GU['JPN']], (40, 40, 225), .6 * kJP)
    # Uzbekistan: red pulse in hook / debt scenes, blue otherwise
    kRed = 1 - win(S('kim') - .1, S('engq') + .3)
    tint([GU['UZB']], RD, (.45 + .1 * math.sin(t * 5)) * kRed * ease((t + .4) / .4))
    tint([GU['UZB']], BL, .5 * (1 - kRed))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    outline(GU['UZB'], (80, 80, 245), ease((t + .2) / 1.0) * kRed); outline(GU['UZB'], BL, 1 - kRed)
    def flow(a_, b_, col, t0, t1, bend=.18):
        """curved money flow with moving dots + arrow head"""
        k = ease((t - t0) / .9); al_ = clip((t - t0) / .2) * clip((t1 - t) / .3)
        if k <= 0 or al_ <= 0: return
        p0, p1 = P(Tx, M, *a_), P(Tx, M, *b_); v = p1 - p0; nrm = np.array([v[1], -v[0]]) * bend; c = (p0 + p1) / 2 + nrm
        us = np.linspace(0, k, 60)[:, None]; pts = (1 - us) ** 2 * p0 + 2 * us * (1 - us) * c + us ** 2 * p1
        lay = img.copy(); g2 = glow.copy()
        cv2.polylines(lay, [np.int32(pts * 4)], False, (18, 18, 26), 26, cv2.LINE_AA, 2); cv2.polylines(lay, [np.int32(pts * 4)], False, col, 16, cv2.LINE_AA, 2)
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]; x = (t * 150) % 60
        while x < L[-1]:
            pp = [np.interp(x, L, pts[:, j]) for j in (0, 1)]; cv2.circle(lay, tuple(np.int32(np.array(pp) * 4)), 5 * 4, (255, 255, 255), -1, cv2.LINE_AA, 2); x += 60
        e = pts[-1]; dv = pts[-1] - pts[-6]; dv = dv / (np.linalg.norm(dv) + 1e-6); n_ = np.array([-dv[1], dv[0]])
        tri = np.array([e + dv * 46, e - dv * 8 + n_ * 36, e - dv * 8 - n_ * 36]); cv2.fillPoly(lay, [np.int32(tri * 4)], col, cv2.LINE_AA, 2)
        cv2.polylines(g2, [np.int32(pts / 2)], False, col, 12, cv2.LINE_AA)
        cv2.addWeighted(lay, al_, img, 1 - al_, 0, img); cv2.addWeighted(g2, al_, glow, 1 - al_, 0, glow)
    GO = (70, 195, 245)
    flow((101.0, 35.5), (67.5, 41.0), GO, S('tort') - .2, S('engq') - .2, -.15)
    flow((137.0, 36.0), (67.5, 41.0), GO, S('uch2') - .2, S('engq') - .2, -.12)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def fade(t0, t1): return int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    def lab(lo, la, s, t0, t1, f=None, col=CREAM, dy=0):
        a = fade(t0, t1)
        if a > 0: f = f or PM(44, 'ExtraBold'); x, y = P(Tx, M, lo, la); tw_ = d.textlength(s, font=f); x = min(max(x, tw_ / 2 + 30), W - tw_ / 2 - 30); d.text((x - tw_ / 2, y - f.size / 2 + dy), s, font=f, fill=col + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a * 2 // 3))
    uzl = "O'ZBEKISTON"
    # hook
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 180, "HAR BIR ODAMGA", PM(96, 'Black'), CREAM, a, sw=5)
        a2 = int(a * clip((t - S('ming1') + .1) / .2))
        if a2: z = 1.2 - .2 * ease((t - S('ming1') + .1) / .3); ctr(d, 300, "1 200 $ QARZ", PM(int(130 * z), 'Black'), RED2, a2, sw=6)
        lab(64.0, 41.8, uzl, -.4, h1, PM(40, 'ExtraBold'))
    # bars 2021 vs 2026
    p0, p1 = S('xul') + .05, S('shu') - .3; a = fade(p0, p1)
    if a > 0:
        ctr(d, 170, "DAVLAT QARZI", PM(84, 'ExtraBold'), CREAM, a, sw=4)
        ctr(d, 272, "milliard dollar", PM(38, 'SemiBold'), GOLD, a, sw=3)
        base = 1330; mx = 640
        for cx, yr, v, lbl, t0, col in ((300, "2021 boshi", 23.3, "23", S('y21') + 1.6, GOLD), (780, "2026 1-okt", 48.9, "48,9", S('qirq') - .1, RED2)):
            u = ease((t - t0) / .8); hgt = mx * v / 48.9 * u
            if u > 0:
                d.rounded_rectangle([cx - 140, base - hgt, cx + 140, base], 16, fill=col + (int(a * .92),), outline=(255, 255, 255, a), width=3)
                s = lbl if u >= 1 else str(round(v * u)); ctr(d, base - hgt - 160, s, PM(130, 'Black'), CREAM, a, cx, 6)
            at = int(a * clip((t - t0 + .7) / .3)); ctr(d, base + 22, yr, PM(54, 'Black'), CREAM, at, cx, 4)
        if t > S('ikki2') - .1:
            u = ease((t - S('ikki2') + .1) / .25); card(d, W / 2, 1440, "2 BARAVARDAN KO'P", 0, 99, int(a * u), PM(int(66 * (1.25 - .25 * u)), 'Black'), cx=True, bg=DRED, ol=WHITE)
    # per person + family
    q0, q1 = S('shu') - .15, S('kim') - .2; a = fade(q0, q1)
    if a > 0:
        ctr(d, 170, "QARZNI HAMMAGA", PM(84, 'ExtraBold'), CREAM, a, sw=4); ctr(d, 270, "BO'LSAK", PM(84, 'ExtraBold'), GOLD, a, sw=4)
        if t > S('ming2') - .2:
            u = ease((t - S('ming2') + .2) / .3); aa = int(a * u)
            d.rounded_rectangle([90, 430, W - 90, 760], 24, fill=NAVY + (int(aa * .93),), outline=GOLD + (aa,), width=4)
            person(d, 200, 490, 1.25, CREAM, aa)
            d.text((320, 455), "1 ODAMGA", font=PM(52, 'ExtraBold'), fill=CREAM + (aa,))
            d.text((320, 520), "1 200 $+", font=PM(150, 'Black'), fill=RED2 + (aa,))
        if t > S('besh') - .1:
            for i in range(5):
                u = ease((t - S('besh') - i * .12) / .25)
                if u > 0: person(d, 180 + i * 180, 1150 + 40 * (1 - u), 1.0, (240, 200, 120) if i < 2 else CREAM, int(a * u))
            ctr(d, 1060, "5 KISHILIK OILAGA", PM(60, 'ExtraBold'), CREAM, int(a * clip((t - S('besh') + .1) / .25)), sw=4)
        if t > S('olti') - .1:
            u = ease((t - S('olti') + .1) / .3); card(d, W / 2, 1335, "6 000 $ DAN ORTIQ", 0, 99, int(a * u), PM(int(80 * (1.25 - .25 * u)), 'Black'), cx=True, bg=DRED, ol=WHITE)
    # creditors: banks
    c0, c1 = S('kim') - .05, S('dav') - .1; a = fade(c0, c1)
    if a > 0:
        ctr(d, 170, "KIMDAN", PM(96, 'Black'), CREAM, a, sw=5); ctr(d, 285, "OLGANMIZ?", PM(96, 'Black'), GOLD, a, sw=5)
        for y, nm, val, w_, pre, t0 in ((470, "JAHON BANKI", "9 mlrd $", 9.18 / 9.18, S('jahon'), S('toqq')), (800, "OSIYO TARAQQIYOT BANKI", "8 mlrd $", 8.12 / 9.18, S('osiyo'), S('sakk'))):
            aa = int(a * clip((t - pre + .1) / .25)); u = ease((t - t0 + .1) / .7)
            if aa:
                d.rounded_rectangle([70, y, W - 70, y + 290], 22, fill=NAVY + (int(aa * .93),), outline=GOLD + (aa,), width=4)
                d.text((110, y + 24), nm, font=PM(46, 'ExtraBold'), fill=CREAM + (aa,))
                if u > 0: d.text((110, y + 84), val, font=PM(100, 'Black'), fill=GOLD + (int(aa * clip(u * 3)),)); d.rounded_rectangle([110, y + 216, 110 + 34 + (W - 254) * w_ * u, y + 256], 12, fill=GOLD + (aa,))
    # creditors: countries
    k0, k1 = S('dav') - .05, S('engq') - .2; a = fade(k0, k1)
    if a > 0:
        ctr(d, 170, "DAVLATLAR ICHIDA", PM(80, 'ExtraBold'), CREAM, a, sw=4)
        lab(64.0, 41.8, uzl, k0, k1, PM(36, 'ExtraBold'))
        if t > S('xit') - .2:
            lab(96.0, 38.5, "XITOY", S('xit') - .2, k1, PM(78, 'Black'), (255, 215, 130))
            lab(96.0, 35.3, "4 mlrd $", S('tort') - .1, k1, PM(70, 'Black'), CREAM)
            card(d, W / 2, 285, "1-O'RIN", S('xit') - .2, t, int(a * clip((t - S('xit') + .2) / .2)), PM(54, 'Black'), cx=True, bg=DRED, ol=WHITE)
        if t > S('yap') - .2:
            lab(136.0, 42.5, "YAPONIYA", S('yap') - .2, k1, PM(58, 'Black'), (255, 205, 195))
            lab(136.0, 31.5, "3 mlrd $", S('uch2') - .1, k1, PM(62, 'Black'), CREAM)
    # budget support
    b0, b1 = S('engq') - .05, S('siz') - .15; a = fade(b0, b1)
    if a > 0:
        ctr(d, 170, "TASHQI QARZNING", PM(80, 'ExtraBold'), CREAM, a, sw=4); ctr(d, 268, "YARMIDAN KO'PI", PM(80, 'ExtraBold'), GOLD, a, sw=4)
        if t > S('y21b') - .2:
            u = ease((t - S('y21b') + .2) / .3); ctr(d, 1000, "21 mlrd $", PM(int(190 * (1.2 - .2 * u)), 'Black'), CREAM, int(a * u), sw=7)
            # half bar
            aa = int(a * u); d.rounded_rectangle([110, 1240, W - 110, 1290], 14, fill=(40, 44, 60, int(aa * .9)), outline=WHITE + (aa,), width=2)
            d.rounded_rectangle([110, 1240, 110 + (W - 220) * .507 * ease((t - S('y21b')) / .8), 1290], 14, fill=RED2 + (aa,))
        if t > S('byu') - .2: card(d, W / 2, 1340, "BYUDJETNI QO'LLAB-QUVVATLASHGA", S('byu') - .2, t, int(a * clip((t - S('byu') + .2) / .2)), PM(46, 'Black'), cx=True, bg=DRED, ol=WHITE)
    # question
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 180, "BU QARZ", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 305, "NIMAGA AYLANADI?", PM(80, 'Black'), GOLD, a, sw=5)
        for i, (s, col, t0) in enumerate((("YO'L VA ZAVOD", (30, 120, 60), S('yol')), ("BOLALARGA QOLADI", (170, 30, 30), S('bol')))):
            u = ease((t - t0 + .1) / .3)
            if u > 0: card(d, W / 2, 470 + i * 120 + 30 * (1 - u), s, 0, 99, int(a * u), PM(58, 'Black'), cx=True, bg=col, ol=WHITE)
        if t > S('izoh') - .3: card(d, W / 2, 1330, "IZOHDA YOZING", S('izoh') - .3, t, int(255 * clip((t - S('izoh') + .3) / .25)), PM(54, 'Black'), cx=True)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: Iqtisodiyot va moliya vazirligi (1.10.2026, 1.01.2021), stat.uz", font=PM(20, 'Medium'), fill=(255, 255, 255, 170))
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
