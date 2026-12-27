#!/usr/bin/env python3
"""Migrant — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_migrant/'; OUT = D + 'out'; NE = D + 'ne/'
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
K = dict(ket=T('ketdi?'), xul=T('Xullas'), s715=T('yetti'), bir=T('Bir', 9), s321=T('uch', 10), ish=T('Ish'), otg=T("o'tgan"), m177=T('million'), buy=T('bu', 18), m154=T('million', 18.6),
         neg=T('Nega', 20), qon=T('qonunlar'), huj=T('hujjatlar'), yan=T('Birinchi', 25), mig=T('migrant'), oila=T('oila'), old=T('oldindan'), tol=T("To'lamasa"), pat=T('patent'),
         und=T('Unda'), sen=T('Sentabrda'), yev=T('Yevropada'), s258=T('ikki', 37), qoz=T("Qozog'istonda"), s84=T('sakson'), tur=T('Turkiyada'), s72=T('yetmish', 42), kor=T('Koreyada'), s46=T('qirq', 43),
         siz=T('Sizning', 44), izoh=T('izohda'), saq=T('Saqlab'))
S = K.__getitem__
# ---------- geodata ----------
r = shapefile.Reader(NE + 'ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
G = {}
for sr in r.iterShapeRecords():
    d_ = dict(zip(fl, sr.record)); g = shape(sr.shape.__geo_interface__)
    if g.bounds[0] > 150 or g.bounds[3] < 0 or g.bounds[2] < -15: continue
    G.setdefault(d_['ADM0_A3'], []).append(g.intersection(box(-15, 0, 179, 80)).simplify(.01))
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
RV = (66, 50, 4300, .05); WV = (60, 45, 5400, .05)
KEYS = [(0, 70, 51, 4700, .05), (S('xul') - .2, *RV), (S('neg') - .3, *RV), (S('und') - .2, 58, 50, 4600, .05), (S('sen') - .3, *WV), (S('siz') - .4, *WV),
        (S('siz') + 1.4, 64.3, 41.0, 1500, .15), (DUR, 64.3, 41.0, 1420, .15)]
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
FL = {k: Image.open(D + f'flags/{k}.png').convert('RGB') for k in ('UZB', 'RUS', 'KAZ', 'TUR', 'KOR', 'EUR')}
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
NUMS = [(["uch","yuz","yigirma","bir","ming"],"321 ming"),(["birinchi","noyabr"],"1-noyabr"),(["yetti","yuz","o'n","besh","ming"],"715 ming"),(["to'qqiz","oyda"],"9 oyda"),
 (["bir","million","yetti","yuz","yetmish","ming"],"1 mln 770 ming"),(["bir","million","besh","yuz","qirq","ming."],"1 mln 540 ming."),(["birinchi","yanvardan"],"1-yanvardan"),
 (["ikki","yuz","ellik","sakkiz","ming"],"258 ming"),(["sakson","to'rt","ming,"],"84 ming,"),(["yetmish","ikki","ming,"],"72 ming,"),(["qirq","olti","ming."],"46 ming.")]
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
KEYW = {'rossiyadagi','ketdi','rossiyada','kamaydi','nega','qattiqlashdi','qimmatlashdi','yangi','qoida','patent','bekor','qayerga','ketishyapti','yevropada','izohda','viloyatingizni','qaytganlar','oldindan',"to'lov"}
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
GREEN = (80, 200, 120)
TASH = (69.28, 41.31); MOSC = (37.6, 55.75)
DEST = {'EUR': (12.0, 50.5), 'KAZ': (76.9, 43.25), 'TUR': (29.0, 41.0), 'KOR': (127.0, 37.5)}
EURC = ['DEU', 'GBR', 'POL', 'CZE', 'ROU', 'LTU', 'LVA', 'EST', 'HUN', 'SVK', 'BGR', 'HRV', 'ITA', 'FRA', 'ESP', 'NLD', 'BEL', 'AUT', 'SVN', 'SRB', 'GRC', 'PRT', 'DNK', 'SWE', 'FIN', 'NOR', 'IRL', 'CHE', 'LUX', 'BIH', 'MNE', 'MKD', 'ALB', 'MDA']
EURG = [GU[c] for c in EURC if c in GU]
def bez(p0, p1, n=60, bend=.25):
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; c = (mx - dy * bend, my + dx * bend)
    s = np.linspace(0, 1, n)[:, None]; return (1 - s) ** 2 * np.array(p0) + 2 * (1 - s) * s * np.array(c) + s ** 2 * np.array(p1)
def person(d, cx, cy, s, col, a):
    if a <= 0: return
    d.ellipse([cx - 22 * s, cy - 92 * s, cx + 22 * s, cy - 48 * s], fill=col + (a,), outline=(10, 12, 18, a), width=3)
    d.rounded_rectangle([cx - 34 * s, cy - 42 * s, cx + 34 * s, cy + 40 * s], int(22 * s), fill=col + (a,), outline=(10, 12, 18, a), width=3)
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl, wkm = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    def win(t0, t1, r0=.5, r1=.5): return ease((t - t0) / r0) * (1 - ease((t - t1) / r1))
    dim = .3 * (1 - ease((t - S('xul')) / .5)) + .5 * win(S('ish') - .2, S('neg') - .2) + .5 * win(S('yan') - .3, S('und') - .2) + .55 * win(S('siz') - .2, END0 + 3)
    img = (img * (1 - dim)).astype(np.uint8)
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def tint(geoms, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for g in geoms:
            for p in polys(g): cv2.fillPoly(m, [np.int32(np.clip(Pn(Tx, M, p.exterior.coords) / q, -3000, 3000) * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col; np.maximum(al, mf, out=al)
    glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    BL = (60, 200, 250); RC = (50, 50, 205); GC = (90, 190, 80)
    kD = win(S('sen') - .3, S('siz') - .3)
    tint([GU['RUS']], RC, .5 * win(-.3, S('sen') - .3) * (.85 + .15 * math.sin(t * 5)))
    tint([GU['UZB']], BL, (.45 + .05 * math.sin(t * 4)) * ease((t + .4) / .4))
    if kD > 0:
        tint(EURG, GC, .5 * kD * clip((t - S('yev') + .2) / .3)); tint([GU['KAZ']], GC, .5 * kD * clip((t - S('qoz') + .2) / .3))
        tint([GU['TUR']], GC, .5 * kD * clip((t - S('tur') + .2) / .3)); tint([GU['KOR']], GC, .5 * kD * clip((t - S('kor') + .2) / .3))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    kS = win(S('siz') + .6, END0 + 3)
    if kS > 0:
        for n in REG: outline(REG[n], (215, 225, 240), kS, 2)
    outline(GU['UZB'], BL, ease((t + .2) / 1.0))
    outline(GU['RUS'], (70, 70, 235), win(-.2, S('sen') - .3, 1.2), 3)
    def route(p0, p1, t0, t1, col, wd, bend=.25, sp=.45):
        k = ease((t - t0) / 1.1); a = 1 - ease((t - t1) / .4)
        if k <= 0 or a <= 0: return
        pts = Pn(Tx, M, bez(p0, p1, 60, bend)); n = max(2, int(len(pts) * k)); c = tuple(int(x * a) for x in col)
        cv2.polylines(img, [np.int32(np.clip(pts[:n], -6000, 6000) * 4)], False, c, wd, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(np.clip(pts[:n], -6000, 6000) / 2)], False, c, wd + 3, cv2.LINE_AA)
        if k >= 1:
            for off in (0, .5):
                j = int(((t * sp + off) % 1) * (len(pts) - 1)); pj = tuple(np.int32(np.clip(pts[j], -6000, 6000) * 4))
                cv2.circle(img, pj, 13 * 4, (255, 255, 255), -1, cv2.LINE_AA, 2); cv2.circle(img, pj, 8 * 4, col, -1, cv2.LINE_AA, 2)
    route(MOSC, TASH, .3, S('ish') - .3, (60, 220, 255), 9)
    route(TASH, MOSC, S('qon') - .2, S('und') - .3, (60, 60, 235), 6, -.2)
    for iso, w0 in (('EUR', 'yev'), ('KAZ', 'qoz'), ('TUR', 'tur'), ('KOR', 'kor')):
        route(TASH, DEST[iso], S(w0) - .3, S('siz') - .4, (80, 210, 110), 7, .18 if iso != 'KAZ' else .3)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def fade(t0, t1): return int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    def lab(lo, la, s, t0, t1, f=None, col=CREAM, dy=0):
        a = fade(t0, t1)
        if a > 0:
            f = f or PM(44, 'ExtraBold'); x, y = P(Tx, M, lo, la); x = min(max(x, 30 + d.textlength(s, font=f) / 2), W - 30 - d.textlength(s, font=f) / 2)
            d.text((x - d.textlength(s, font=f) / 2, y - f.size / 2 + dy), s, font=f, fill=col + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a * 2 // 3))
    def num(s_, t0, t1, col=CREAM, y=1090, n=230):
        a = fade(t0, t1)
        if a > 0: u = ease((t - t0) / .3); ctr(d, y, s_, PM(int(n * (1.2 - .2 * u)), 'Black'), col, a, sw=8)
    RB = dict(cx=True, bg=(150, 30, 30), ol=(255, 255, 255)); GB = dict(cx=True, bg=(25, 110, 60), ol=(255, 255, 255))
    def bars(items, p0, p1, mx, vmax, w2=150, fs=64):
        a = fade(p0, p1); base = 1400
        for cx, yr, v, txt, t0, col in items:
            u = ease((t - t0) / .6); hgt = mx * v / vmax * u
            if a > 0 and u > 0:
                d.rounded_rectangle([cx - w2, base - hgt, cx + w2, base], 16, fill=col + (int(a * .92),), outline=(255, 255, 255, a), width=3)
                at2 = int(a * clip((u - .6) / .4)); ctr(d, base - hgt - 2 * fs - 30, txt[0], PM(fs + 20, 'Black'), CREAM, at2, cx, 6); ctr(d, base - hgt - fs - 20, txt[1], PM(fs, 'Black'), CREAM, at2, cx, 5)
            at_ = int(a * clip((t - p0) / .3)); ctr(d, base + 18, yr, PM(44, 'Black'), CREAM, at_, cx, 4)
    def hbars(rows, p1, vmax):
        for i, (iso, nm, v, t0, col) in enumerate(rows):
            a = fade(t0, p1)
            if a <= 0: continue
            y = 1130 + i * 100; u = ease((t - t0) / .6); wbar = 480 * v / vmax * u
            flag(im, iso, 110, y - 4, 96, a, t); d2 = ImageDraw.Draw(im, 'RGBA')
            d2.text((175, y - 6), nm, font=PM(40, 'Black'), fill=CREAM + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a))
            d2.rounded_rectangle([175, y + 46, 175 + max(8, wbar), y + 86], 10, fill=col + (int(a * .95),), outline=(255, 255, 255, a), width=2)
            d2.text((190 + wbar, y + 34), f"{round(v * u)} ming", font=PM(48, 'Black'), fill=CREAM + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a))
        return ImageDraw.Draw(im, 'RGBA')
    # HOOK
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 170, "321 MING O'ZBEK", PM(96, 'Black'), CREAM, a, sw=5)
        a2 = int(a * clip((t - S('ket') + .3) / .2))
        if a2: z = 1.2 - .2 * ease((t - S('ket') + .3) / .3); ctr(d, 290, "ROSSIYADAN KETDI", PM(int(84 * z), 'Black'), RED2, a2, sw=5)
        lab(48, 58, "ROSSIYA", -.2, h1, PM(60, 'Black'), RED2); lab(64.5, 41.5, "O'ZBEKISTON", .3, h1, PM(46, 'Black'))
    # 715
    p0, p1 = S('xul'), S('ish') - .1; a = fade(p0, p1)
    if a > 0:
        ctr(d, 170, "ROSSIYADA ISHLAYDI", PM(84, 'Black'), CREAM, a, sw=5); ctr(d, 280, "o'zbekistonliklar · 1-noyabr 2026", PM(42, 'SemiBold'), GOLD, a, sw=3)
        num("715 MING", S('s715') - .2, p1, GOLD, 840, 190)
        if t > S('s321') - .1: card(d, W / 2, 1120, "BIR YILDA 321 MING KAM", S('s321') - .1, t, int(a * clip((t - S('s321') + .1) / .2)), PM(60, 'Black'), **RB)
    # kirishlar
    k0, k1 = S('ish') - .05, S('neg') - .1; a = fade(k0, k1)
    if a > 0:
        ctr(d, 170, "ISH UCHUN KIRISH", PM(96, 'Black'), CREAM, a, sw=5); ctr(d, 285, "Rossiyaga, yanvar-sentabr", PM(42, 'SemiBold'), GOLD, a, sw=3)
        bars(((310, "2025", 177, ("1 MLN", "770 MING"), S('m177') - .4, (120, 130, 150)), (770, "2026", 154, ("1 MLN", "540 MING"), S('m154') - .4, RED2)), S('otg') - .2, k1, 640, 177)
        if t > S('m154') + .8: card(d, W / 2, 420, "230 MING KAM", S('m154') + .8, t, int(a * clip((t - S('m154') - .8) / .2)), PM(60, 'Black'), **RB)
    # nega
    n0, n1 = S('neg') - .05, S('yan') - .1; a = fade(n0, n1)
    if a > 0:
        z = 1.25 - .25 * ease((t - n0) / .3); ctr(d, 170, "NEGA?", PM(int(130 * z), 'Black'), RED2, a, sw=6); ctr(d, 330, "ekspertlar fikri", PM(44, 'SemiBold'), GOLD, a, sw=3)
        if t > S('qon') - .15: card(d, W / 2, 1060, "QONUNLAR QATTIQLASHDI", S('qon') - .15, t, int(a * clip((t - S('qon') + .15) / .2)), PM(60, 'Black'), cx=True)
        if t > S('huj') - .15: card(d, W / 2, 1200, "HUJJATLAR QIMMATLASHDI", S('huj') - .15, t, int(a * clip((t - S('huj') + .15) / .2)), PM(60, 'Black'), cx=True)
    # yangi qoida
    q0, q1 = S('yan') - .05, S('und') - .1; a = fade(q0, q1)
    if a > 0:
        ctr(d, 170, "1-YANVARDAN", PM(110, 'Black'), GOLD, a, sw=5); ctr(d, 300, "ROSSIYADA YANGI QOIDA", PM(60, 'Black'), CREAM, int(a * clip((t - S('yan') - .5) / .3)), sw=4)
        am = fade(S('mig') - .2, q1); person(d, W / 2, 760, 1.7, GOLD, am); ctr(d, 850, "MIGRANT", PM(46, 'Black'), GOLD, am, sw=4)
        for i, x in enumerate((180, 330, 750, 900)):
            af = fade(S('oila') - .3 + i * .12, q1); person(d, x, 790, 1.15 if i in (0, 3) else .9, CREAM, af)
        if t > S('old') - .1: card(d, W / 2, 940, "HAR BIRI UCHUN OLDINDAN TO'LOV", S('old') - .1, t, int(a * clip((t - S('old') + .1) / .2)), PM(48, 'Black'), cx=True)
        if t > S('tol') - .1:
            at = int(a * clip((t - S('tol') + .1) / .2)); z = 1.3 - .3 * ease((t - S('tol') + .1) / .25)
            card(d, W / 2, 1110, "TO'LAMASA - PATENT BEKOR", S('tol') - .1, t, at, PM(int(58 * z), 'Black'), **RB)
        ctr(d, 1260, "qonun 241-FZ, 26.07.2026", PM(34, 'SemiBold'), (220, 220, 220), int(a * clip((t - S('old')) / .3)), sw=3)
    # qayerga
    r0, r1 = S('und') - .05, S('siz') - .1; a = fade(r0, r1)
    if a > 0:
        ctr(d, 170, "QAYERGA KETISHYAPTI?", PM(84, 'Black'), CREAM, a, sw=5)
        ctr(d, 280, "xorijda ishlayotganlar · sentabr 2026", PM(42, 'SemiBold'), GOLD, int(a * clip((t - S('sen') + .3) / .3)), sw=3)
        lab(74, 47.6, "QOZOG'ISTON", S('qoz') - .2, r1, PM(42, 'Black'), (150, 240, 150))
        lab(110, 36.5, "KOREYA", S('kor') - .2, r1, PM(42, 'Black'), (150, 240, 150))
        d = hbars((('EUR', "YEVROPA", 258, S('s258') - .3, (60, 170, 90)), ('KAZ', "QOZOG'ISTON", 84, S('s84') - .3, (60, 170, 90)),
                   ('TUR', "TURKIYA", 72, S('s72') - .3, (60, 170, 90)), ('KOR', "KOREYA", 46, S('s46') - .3, (60, 170, 90))), r1, 258)
    # savol
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 170, "MAHALLANGIZDAN", PM(96, 'Black'), CREAM, a, sw=5); ctr(d, 290, "ROSSIYADAN QAYTGANLAR BORMI?", PM(58, 'Black'), GOLD, a, sw=5)
        if t > S('izoh') - .5: card(d, W / 2, 1360, "VILOYATINGIZNI IZOHDA YOZING", S('izoh') - .5, t, int(255 * clip((t - S('izoh') + .5) / .25)), PM(46, 'Black'), cx=True)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: O'zbekiston Migratsiya agentligi, Markaziy bank (UzA 22.12.2026, kun.uz) · gov.uz/migration 17.09.2026", font=PM(18, 'Medium'), fill=(255, 255, 255, 170))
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
