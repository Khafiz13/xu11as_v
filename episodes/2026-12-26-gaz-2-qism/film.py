#!/usr/bin/env python3
"""Gaz 2-qism — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_gaz2/'; OUT = D + 'out'; NE = D + 'ne/'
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
K = dict(qim=T('qimmatladi?'), ikk=T('ikkinchi'), xul=T('Xullas'), s380=T('sakson'), hoz=T('Hozir'), s1100=T('ming', 10), bal=T('ballon'), nov=T('noyabrdan'), s40=T('qirq'),
         s100=T('yuz', 15), yar=T('yarim'), endi=T('Endi'), yana=T('yana', 19), dav=T('davlat'), s18=T('sakkiz', 24), olti=T('olti'), kel=T('Kelasi'), besh=T('besh', 29),
         bud=T('budjetida'), osh=T('oshishi'), qan=T('Qancha'), hali=T('hali'), kam=T('Kam'), s60=T('oltmish'), siz=T('Sizning'), izoh=T('izohda'), saq=T('Saqlab'))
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
    if n in REG and REG[n].area > g.area: continue
    REG[n] = g
# ---------- camera ----------
V0 = (64.3, 41.0, 1450, .15)
KEYS = [(0, 64.3, 41.6, 1650, .15), (S('xul'), 64.3, 41.2, 1500, .15), (S('bal') - .2, *V0), (S('dav') - .3, 64.3, 41.0, 1350, .15), (S('bud') - .3, 64.3, 41.0, 1300, .15),
        (S('siz') - .3, 64.3, 41.1, 1400, .15), (DUR, 64.3, 41.0, 1450, .15)]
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
FL = {k: Image.open(D + f'flags/{k}.png').convert('RGB') for k in ('UZB',)}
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
NUMS = [(["uch","yilda"],"3 yilda"),(["deyarli","uch","baravar"],"deyarli 3 baravar"),(["ikki","ming","yigirma","uchinchi","yilda"],"2023-yilda"),(["uch","yuz","sakson","so'm"],"380 so'm"),
 (["ming","bir","yuz","so'm."],"1 100 so'm."),(["o'n","beshinchi","noyabrdan"],"15-noyabrdan"),(["qirq","ming","so'mdan"],"40 000 so'mdan"),(["yuz","ming","so'mga"],"100 000 so'mga"),
 (["ikki","yarim","baravar!"],"2,5 baravar!"),(["o'n","sakkiz","trillion"],"18 trillion"),(["olti","trillionga"],"6 trillionga"),(["besh","trillion"],"5 trillion"),(["oltmish","ming","so'm"],"60 000 so'm")]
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
KEYW = {'gaz','qimmatladi','ballon','qimmatlaydimi','trillion','tariflari','oshishi','aytilmagan','ballonmi','izohda','viloyatingizni','baravar','qaytariladi'}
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
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl, wkm = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    dim = .55 * (1 - ease((t - S('xul')) / .5)) + .3 * ease((t - S('endi') + .2) / .5) * (1 - ease((t - S('dav') + .2) / .5))
    img = (img * (1 - dim)).astype(np.uint8)
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def win(t0, t1, r0=.5, r1=.5): return ease((t - t0) / r0) * (1 - ease((t - t1) / r1))
    def tint(geoms, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for g in geoms:
            for p in polys(g): cv2.fillPoly(m, [np.int32(np.clip(Pn(Tx, M, p.exterior.coords) / q, -3000, 3000) * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col; np.maximum(al, mf, out=al)
    glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    BL = (60, 200, 250); RC = (50, 50, 205)
    tint([GU['UZB']], BL, (.45 + .05 * math.sin(t * 4)) * ease((t + .4) / .4) * (1 - .6 * win(S('bud') - .1, S('kam') - .1)))
    names = list(REG.keys()); kR = win(S('bud') - .1, S('kam') - .2)
    if kR > 0:
        for i, n in enumerate(names):
            ph = (t - S('bud')) * 3 - i * .35; kk = clip(1 - abs(((ph % 5) - 1))) if ph > 0 else 0
            tint([REG[n]], RC, .55 * kk * kR)
    kT = 0
    kS = win(S('siz') + .3, END0 + 2)
    if kS > 0:
        for i, n in enumerate(names): tint([REG[n]], RC if i % 2 else (40, 110, 230), .5 * kS * clip((t - S('siz') - .3 - i * .08) / .3))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    kB = win(S('bud') - .1, END0 + 2)
    if kB > 0:
        for n in names: outline(REG[n], (200, 215, 235), kB, 2)
    outline(GU['UZB'], BL, ease((t + .2) / 1.0))
    if kT > 0: outline(REG['Tashkent'], (70, 70, 245), kT, 4)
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
    def bars(items, p0, p1, mx, vmax, w2=135, fs=130, fmt=None):
        a = fade(p0, p1); base = 1330
        for cx, yr, v, t0, col in items:
            u = ease((t - t0) / .6); hgt = mx * v / vmax * u
            if a > 0 and u > 0:
                d.rounded_rectangle([cx - w2, base - hgt, cx + w2, base], 16, fill=col + (int(a * .92),), outline=(255, 255, 255, a), width=3); ctr(d, base - hgt - fs - 25, (fmt or (lambda z: str(round(z))))(v * u), PM(fs, 'Black'), CREAM, a, cx, 6)
            at_ = int(a * clip((t - p0) / .3)); ctr(d, base + 18, yr, PM(44, 'Black'), CREAM, at_, cx, 4)
    def bulb(cx, cy, r, on, a):
        """oddiy lampochka: on=1 yonadi, 0 o'chgan"""
        if a <= 0: return
        if on > 0 and int(a * on * .07) > 0:
            for k in range(6, 0, -1): d.ellipse([cx - r * (1 + k * .25), cy - r * (1 + k * .25), cx + r * (1 + k * .25), cy + r * (1 + k * .25)], fill=(255, 210, 90, int(a * on * .07)))
        col = tuple(int(c1 * on + c0 * (1 - on)) for c1, c0 in zip((255, 226, 120), (70, 72, 80)))
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (a,), outline=(20, 20, 24, a), width=6)
        d.rounded_rectangle([cx - r * .45, cy + r * .8, cx + r * .45, cy + r * 1.45], 8, fill=(150, 155, 165, a), outline=(20, 20, 24, a), width=5)
        for j in range(3): d.line([cx - r * .45, cy + r * (.98 + j * .16), cx + r * .45, cy + r * (.98 + j * .16)], fill=(60, 62, 70, a), width=5)
    def flame(cx, cy, r, a, k=1.0):
        """ko'k gaz olovi (titraydi)"""
        if a <= 0: return
        for j in range(6, 0, -1):
            rr = r * (1 + j * .28); d.ellipse([cx - rr, cy - rr * .9, cx + rr, cy + rr * 1.1], fill=(60, 140, 255, int(a * .06 * k)))
        def tear(rx, ry, oy, col, ph):
            pts = []
            for i in range(60):
                th = 2 * math.pi * i / 60; wob = 1 + .07 * math.sin(t * 13 + ph) * math.cos(th / 2)
                pts.append((cx + rx * math.sin(th) * abs(math.sin(th / 2)) ** 1.2 * wob + 6 * math.sin(t * 9 + ph) * (1 + math.cos(th)) / 2, cy + oy - ry * math.cos(th)))
            d.polygon(pts, fill=col + (a,))
        tear(r * .95, r * 1.45, 0, (40, 105, 235), 0); tear(r * .6, r * .95, r * .45, (130, 200, 255), 1.3); tear(r * .3, r * .45, r * .85, (235, 248, 255), 2.1)
        d.rounded_rectangle([cx - r * 1.2, cy + r * 1.55, cx + r * 1.2, cy + r * 1.8], 10, fill=(90, 95, 105, a), outline=(20, 20, 24, a), width=4)
    def sp(z): return f"{round(z):,}".replace(',', ' ')
    # HOOK
    h1 = S('xul') - .05; a = fade(-.4, h1)
    if a > 0:
        ctr(d, 170, "GAZ 3 YILDA", PM(110, 'Black'), CREAM, a, sw=5)
        a2 = int(a * clip((t - 1.45) / .2))
        if a2: z = 1.2 - .2 * ease((t - 1.45) / .3); ctr(d, 300, "DEYARLI 3 BARAVAR", PM(int(92 * z), 'Black'), RED2, a2, sw=5)
        a3 = int(a * clip((t - 2.55) / .2))
        if a3: ctr(d, 420, "QIMMATLADI", PM(96, 'Black'), RED2, a3, sw=5)
        flame(W / 2, 820, 120, a)
        if t > S('ikk') - .2: card(d, W / 2, 1180, "GAZ · 2-QISM", S('ikk') - .2, t, int(a * clip((t - S('ikk') + .2) / .2)), PM(56, 'Black'), cx=True)
    # 1 kub gaz
    p0, p1 = S('xul'), S('bal') - .1; a = fade(p0, p1)
    if a > 0:
        ctr(d, 170, "1 KUB GAZ", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 295, "aholi uchun, me'yor ichida (so'm)", PM(42, 'SemiBold'), GOLD, a, sw=3)
        bars(((320, "2023", 380, S('s380') - .5, (120, 130, 150)), (760, "HOZIR", 1100, S('s1100') - .3, RED2)), p0, p1, 640, 1100, fs=120, fmt=sp)
        if t > S('s1100') + .6: card(d, W / 2, 1440, "DEYARLI 3 BARAVAR", S('s1100') + .6, t, int(a * clip((t - S('s1100') - .6) / .2)), PM(60, 'Black'), **RB)
    # ballon
    b0, b1 = S('bal') - .05, S('endi') - .1; a = fade(b0, b1)
    if a > 0:
        ctr(d, 170, "GAZ BALLON", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 295, "20 kg, 15-noyabrdan (so'm)", PM(42, 'SemiBold'), GOLD, a, sw=3)
        bars(((310, "OLDIN", 40000, S('s40') - .3, (120, 130, 150)), (770, "HOZIR", 100000, S('s100') - .2, RED2)), b0, b1, 600, 100000, fs=96, fmt=sp)
        if t > S('yar') - .2: card(d, W / 2, 1440, "2,5 BARAVAR", S('yar') - .2, t, int(a * clip((t - S('yar') + .2) / .2)), PM(64, 'Black'), **RB)
    # asosiy savol
    q0, q1 = S('endi') - .05, S('dav') - .1; a = fade(q0, q1)
    if a > 0:
        ctr(d, 170, "ASOSIY SAVOL", PM(100, 'Black'), CREAM, a, sw=5)
        a2 = int(a * clip((t - S('yana') + .05) / .2))
        if a2: z = 1.2 - .2 * ease((t - S('yana')) / .3); ctr(d, 300, "YANA", PM(int(120 * z), 'Black'), RED2, a2, sw=5); ctr(d, 440, "QIMMATLAYDIMI?", PM(int(96 * z), 'Black'), RED2, a2, sw=5)
        flame(W / 2, 900, 110, a)
    # davlat sarfi
    s0, s1 = S('dav') - .05, S('bud') - .1; a = fade(s0, s1)
    if a > 0:
        ctr(d, 170, "DAVLAT SARFI", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 295, "gazni arzon ushlab turishga, trillion so'm", PM(40, 'SemiBold'), GOLD, a, sw=3)
        bars(((200, "2023", 18, S('s18') - .5, (120, 130, 150)), (540, "2026", 5.9, S('olti') - .3, GOLD), (880, "2027 REJA", 5, S('besh') - .3, RED2)), s0, s1, 600, 18, 120, 110,
             fmt=lambda z: (f"{z:.1f}".replace('.', ',') if z < 10 and abs(z - round(z)) > .05 else str(round(z))))
        if t > S('besh') + .4: card(d, W / 2, 1440, "18 DAN 5 GA TUSHADI", S('besh') + .4, t, int(a * clip((t - S('besh') - .4) / .2)), PM(56, 'Black'), **RB)
    # budjet
    u0, u1 = S('bud') - .05, S('kam') - .1; a = fade(u0, u1)
    if a > 0:
        ctr(d, 170, "2027 BUDJETI", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 295, "Iqtisodiyot va moliya vazirligi", PM(42, 'SemiBold'), GOLD, a, sw=3)
        if t > S('bud') + .5: card(d, W / 2, 420, "GAZ VA SVET TARIFI", S('bud') + .5, t, int(a * clip((t - S('bud') - .5) / .2)), PM(54, 'Black'), cx=True)
        if t > S('osh'): card(d, W / 2, 530, "OSHISHI HISOBGA OLINGAN", S('osh'), t, int(a * clip((t - S('osh')) / .2)), PM(54, 'Black'), **RB)
        if t > S('qan') - .1: num("QANCHA? QACHON?", S('qan') - .1, u1, GOLD, 1060, 100)
        if t > S('hali'): card(d, W / 2, 1360, "HALI AYTILMAGAN", S('hali'), t, int(a * clip((t - S('hali')) / .2)), PM(60, 'Black'), **RB)
    # kompensatsiya
    k0, k1 = S('kam') - .05, S('siz') - .1; a = fade(k0, k1)
    if a > 0:
        ctr(d, 170, "KOMPENSATSIYA", PM(100, 'Black'), CREAM, a, sw=5); ctr(d, 290, "kam ta'minlangan oilalarga, har ballonga", PM(40, 'SemiBold'), GOLD, a, sw=3)
        if t > S('s60') - .2:
            num("60 000", S('s60') - .2, k1, GOLD, 900, 210)
            card(d, W / 2, 1250, "SO'M QAYTARILADI", S('s60') + .3, t, int(a * clip((t - S('s60') - .3) / .2)), PM(56, 'Black'), **GB)
    # savol
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 170, "UYINGIZDA GAZ BORMI", PM(84, 'Black'), CREAM, a, sw=5); ctr(d, 285, "YOKI BALLONMI?", PM(104, 'Black'), GOLD, a, sw=5)
        flame(W / 2, 640, 70, a)
        if t > S('izoh') - .6: card(d, W / 2, 1360, "VILOYATINGIZNI IZOHDA YOZING", S('izoh') - .6, t, int(255 * clip((t - S('izoh') + .6) / .25)), PM(46, 'Black'), cx=True)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 150), "Manba: Iqtisodiyot va moliya vazirligi, Budjetnoma 2027-2029 (gazeta.uz, uzdaily.uz 10-15.12.2026)", font=PM(19, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 120), "VM 243-son qarori (1.06.2026) · vaqt.uz 28.07.2026 · UzA 24.11.2026", font=PM(19, 'Medium'), fill=(255, 255, 255, 170))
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
