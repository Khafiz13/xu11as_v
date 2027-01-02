#!/usr/bin/env python3
"""QazETA — Qozog'iston ruxsatnomasi — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, os, cv2, numpy as np, shapefile
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_qazeta/'; OUT = D + 'out'; NE = D + 'ne/'
INT = '/usr/share/fonts/opentype/inter/'
def PM(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))
CREAM = (246, 238, 224); GOLD = (226, 186, 98); NAVY = (16, 28, 50); REDR = (200, 48, 44)

# ---------- words ----------
WT = [x for x in json.load(open(f'{OUT}/wt.json')) if x[2] not in ('—', '-', '–')]
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 1.8, 2); END0 = VEND + .3
K = dict(xul=T('Xullas'))
K['qaz'] = T('Qaz-eta', K['xul']); K['yan'] = T('yanvardan'); K['ost'] = T('Ostona'); K['olm'] = T('Olmaota'); K['mart'] = T('martdan'); K['hamma'] = T('hamma')
K['iyg'] = T('Iyulgacha'); K['ogoh'] = T('ogohlantiradi'); K['iy1'] = T('iyuldan', K['iyg']); K['kirm'] = T('kiritmaydi')
K['ariza'] = T('Ariza'); K['s72'] = T('yetmish'); K['tel'] = T('telefon'); K['bep'] = T('bepul'); K['k180'] = T('yuz', K['bep'])
K['b16'] = T("O'n", K['k180']); K['b65'] = T('oltmish'); K['ker'] = T('kerak', K['b65'])
K['otg'] = T("O'tgan"); K['mln'] = T('bir', K['otg'] + 1.5); K['marta'] = T('marta')
K['siz'] = T('Siz'); K['izoh'] = T('Izohda'); K['saq'] = T('Saqlab'); K['obuna'] = T('Obuna', K['saq']); K['ert'] = T('Ertaga')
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
V_KZ = (67.5, 46.5, 3900, .1); V_BOR = (68.5, 42.5, 1700, .15)
KEYS = [(0, 68.5, 42.0, 1500, .18), (S('xul') - .2, 68.8, 43.0, 2100, .15), (S('xul') + 1.2, *V_KZ), (S('ost') - .2, 71.0, 45.6, 3300, .1), (S('olm') + .6, 71.5, 45.2, 3300, .1),
        (S('mart') + .4, 69.5, 44.8, 3300, .1), (S('kirm') + .4, 69.5, 44.8, 3300, .1), (S('ariza') + .4, *V_KZ), (S('b16') + .2, 67.0, 45.5, 3600, .1), (S('otg') + .3, 69.5, 42.5, 1500, .15),
        (S('siz') + .5, 68.0, 44.5, 3000, .12), (DUR, 68.0, 44.5, 2700, .12)]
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
NUMS = [(["yetmish", "ikki"], "72"), (["yuz", "sakson"], "180"), (["o'n", "olti"], "16"), (["oltmish", "besh"], "65"), (["o'n", "bir"], "11"),
        (["bir", "million", "ikki", "yuz", "sakson", "ming"], "1 280 000"), (["birinchi", "iyuldan"], "1-iyuldan"), (["birinchi", "yanvardan"], "1-yanvardan"), (["birinchi", "martdan"], "1-martdan"), (["qaz-eta."], "QazETA.")]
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
KEYW = {'qazeta.', 'ruxsatnoma', 'ruxsatnomasi', 'ruxsatnomasiz', 'kiritmaydi.', 'bepul,', 'ostona', 'olmaota', 'cobalt', 'izohda', 'obuna', 'qaytarishadi?', 'iyuldan'}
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

def ctr(d, y, s, f, col, a, x=W / 2, sw=0):
    if a <= 0: return  # Pillow 13: alfa=0 shaffof emas
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 12, 18, a))
RED2 = (232, 72, 62); GREEN = (70, 190, 120)
FL = {k: Image.open(D + f'flags/{k}.png').convert('RGB') for k in ('UZB', 'KAZ')}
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
AIR = {'ost': (71.43, 51.13, 'OSTONA'), 'olm': (76.89, 43.24, 'OLMAOTA')}
TASH = (69.24, 41.31); SHYM = (69.59, 42.32); ALM = (76.89, 43.24)
# UZ-KZ chegara chizig'i (umumiy chegara)
try:
    BORDER = GU['UZB'].boundary.intersection(GU['KAZ'].buffer(.06))
except Exception:
    BORDER = None
def lines_of(g):
    if g is None or g.is_empty: return []
    return [l for l in (g.geoms if hasattr(g, 'geoms') else [g]) if l.geom_type == 'LineString']
BL_ = lines_of(BORDER)

def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl, wkm = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def tint(geoms, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for g in geoms:
            for p in polys(g): cv2.fillPoly(m, [np.int32(np.clip(Pn(Tx, M, p.exterior.coords) / q, -3000, 3000) * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col; np.maximum(al, mf, out=al)
    glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    BL = (60, 200, 250); RC = (50, 50, 205)
    kKZ = ease((t - .2) / .5)
    tint([GU['KAZ']], RC, (.42 + .06 * math.sin(t * 3)) * kKZ)
    tint([GU['UZB']], BL, (.5 + .05 * math.sin(t * 4)) * ease((t + .4) / .4))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    outline(GU['KAZ'], (70, 70, 245), ease((t - .1) / 1.2), 4)
    outline(GU['UZB'], BL, ease((t + .2) / 1.0))
    # chegara pulsi: hook va "hamma chegara punktlarida", "kiritmaydi"
    kb = max(clip((S('xul') - t) / .4) * clip(t / .3), clip((t - S('hamma') + .1) / .3) * clip((S('iyg') - t) / .3), clip((t - S('iy1') + .1) / .3) * clip((S('ariza') - t) / .3))
    if kb > 0:
        pul = .6 + .4 * math.sin(t * 9)
        for l in BL_:
            pts = np.clip(Pn(Tx, M, l.coords), -6000, 6000)
            cv2.polylines(img, [np.int32(pts * 4)], False, (40, 40, 255), int(6 + 4 * pul), cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts / 2)], False, (40, 40, 255), int(8 * kb * pul) + 1, cv2.LINE_AA)
    def flow(a_, b_, col, t0, t1, bend=.18):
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
    GOLDB = (98, 186, 226)
    flow(TASH, SHYM, GOLDB, S('otg') + .1, S('siz') - .1, .25); flow(TASH, ALM, GOLDB, S('otg') + .4, S('siz') - .1, .2)
    flow(TASH, (71.43, 51.13), GOLDB, S('otg') + .7, S('siz') - .1, .15)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def fade(t0, t1): return int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    def lab(lo, la, s, t0, t1, f=None, col=CREAM, dy=0):
        a = fade(t0, t1)
        if a > 0: f = f or PM(44, 'ExtraBold'); x, y = P(Tx, M, lo, la); d.text((x - d.textlength(s, font=f) / 2, y - f.size / 2 + dy), s, font=f, fill=col + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a * 2 // 3))
    RB = dict(cx=True, bg=(150, 30, 30), ol=(255, 255, 255))
    # country labels
    lab(67.5, 48.3, "QOZOG'ISTON", S('xul') + .3, S('yan') - .1, PM(54, 'Black'))
    lab(63.5, 41.2, "O'ZBEKISTON", S('xul') + .3, S('yan') - .1, PM(44, 'Black'), GOLD)
    # ---- HOOK ----
    a = fade(-.4, S('xul') - .05)
    if a > 0:
        ctr(d, 165, "1-IYULDAN", PM(120, 'Black'), CREAM, a, sw=6); ctr(d, 300, "ruxsatnomasi yo'q o'zbekistonlik", PM(50, 'ExtraBold'), GOLD, a, sw=4)
        aa = int(a * clip((t - .3) / .25)); flag(im, 'UZB', 330, 400, 190, aa, t); flag(im, 'KAZ', 750, 400, 190, aa, t)
        ctr(d, 425, "»", PM(110, 'Black'), CREAM, aa, sw=5)
        a2 = int(a * clip((t - 2.2) / .25))
        if a2:
            z = 1.25 - .25 * ease((t - 2.2) / .3); w_ = 470 * z
            d.rounded_rectangle([W / 2 - w_, 1040, W / 2 + w_, 1040 + 190 * z], 30, fill=(200, 36, 40, a2), outline=(255, 255, 255, a2), width=6)
            ctr(d, 1040 + 30 * z, "KIRITILMAYDI", PM(int(112 * z), 'Black'), (255, 255, 255), a2)
            ctr(d, 1250, "chegaradan qaytariladi", PM(52, 'ExtraBold'), CREAM, a2, sw=4)
    # ---- QazETA ----
    a = fade(S('xul'), S('yan') - .1)
    if a > 0:
        u = ease((t - S('qaz') + .1) / .35)
        ctr(d, 160, "QAZETA", PM(int(140 * (1.15 - .15 * u)), 'Black'), CREAM, a, sw=6)
        ctr(d, 345, "Qozog'istonga kirish uchun", PM(48, 'ExtraBold'), GOLD, a, sw=4); ctr(d, 405, "ELEKTRON RUXSATNOMA", PM(60, 'Black'), CREAM, a, sw=5)
    # ---- timeline ----
    TL = ((S('yan') - .1, "1-YANVAR", "Ostona, Olmaota aeroporti", CREAM), (S('mart') - .1, "1-MART", "hamma chegara punktlari", CREAM),
          (S('iyg') - .1, "30-IYUNGACHA", "faqat ogohlantirish", GOLD), (S('iy1') - .1, "1-IYULDAN", "ruxsatnomasiz KIRITMAYDI", RED2))
    a = fade(S('yan') - .15, S('ariza') - .1)
    if a > 0:
        ctr(d, 160, "QACHONDAN?", PM(100, 'Black'), CREAM, a, sw=5)
        for i, (t0, big, small, col) in enumerate(TL):
            aa = int(a * clip((t - t0) / .25))
            if aa <= 0: continue
            y = 1050 + i * 118; x = 70
            d.rounded_rectangle([x, y, W - x, y + 100], 16, fill=NAVY + (int(aa * .92),), outline=(col if col != CREAM else GOLD) + (aa,), width=4)
            d.ellipse([x + 22, y + 30, x + 62, y + 70], fill=col + (aa,))
            d.text((x + 84, y + 14), big, font=PM(54, 'Black'), fill=col + (aa,)); bw = d.textlength(big, font=PM(54, 'Black'))
            d.text((x + 100 + bw, y + 32), small, font=PM(31, 'Bold'), fill=CREAM + (aa,))
    for k_, (lo, la, nm) in AIR.items():
        a = fade(S(k_) - .1, S('ariza') - .1)
        if a > 0:
            x, y = P(Tx, M, lo, la); pls = 1 + .15 * math.sin(t * 8)
            d.ellipse([x - 22 * pls, y - 22 * pls, x + 22 * pls, y + 22 * pls], fill=(230, 50, 50, a), outline=(255, 255, 255, a), width=4)
            ctr(d, y - 80, nm, PM(46, 'Black'), CREAM, a, x, 5)
    # ---- 72 / bepul / 180 ----
    a = fade(S('ariza') - .1, S('b16') - .1)
    if a > 0:
        ctr(d, 160, "QANDAY OLINADI?", PM(92, 'Black'), CREAM, a, sw=5)
        TILES_ = ((S('s72') - .1, "72 SOAT", "safardan oldin", GOLD), (S('tel') - .1, "ILOVA", "telefon orqali", CREAM), (S('bep') - .1, "BEPUL", "hozircha 0 tenge", GREEN), (S('k180') - .1, "180 KUN", "amal qiladi", CREAM))
        for i, (t0, big, small, col) in enumerate(TILES_):
            aa = int(a * clip((t - t0) / .25))
            if aa <= 0: continue
            cx = 290 + (i % 2) * 500; y = 820 + (i // 2) * 330; z = 1.15 - .15 * ease((t - t0) / .3)
            d.rounded_rectangle([cx - 225, y, cx + 225, y + 280], 24, fill=NAVY + (int(aa * .93),), outline=col + (aa,), width=5)
            ctr(d, y + 55, big, PM(int(92 * z) if len(big) < 7 else int(80 * z), 'Black'), col, aa, cx, 4); ctr(d, y + 185, small, PM(38, 'Bold'), CREAM, aa, cx)
    # ---- 16 / 65 ----
    a = fade(S('b16') - .1, S('otg') - .1)
    if a > 0:
        ctr(d, 160, "KIMGA KERAK EMAS?", PM(90, 'Black'), CREAM, a, sw=5)
        for i, (t0, big, small) in enumerate(((S('b16') - .1, "16 YOSHGACHA", "bolalar"), (S('b65') - .1, "65 YOSHDAN", "kattalar"))):
            aa = int(a * clip((t - t0) / .25))
            if aa <= 0: continue
            y = 820 + i * 300
            d.rounded_rectangle([130, y, W - 130, y + 250], 24, fill=NAVY + (int(aa * .93),), outline=GREEN + (aa,), width=5)
            ctr(d, y + 40, big, PM(96, 'Black'), GREEN, aa, sw=4); ctr(d, y + 165, small, PM(44, 'Bold'), CREAM, aa)
        if t > S('ker') - .1: card(d, W / 2, 1440, "RUXSATNOMA SHART EMAS", S('ker') - .1, t, int(a * clip((t - S('ker') + .1) / .2)), PM(50, 'Black'), cx=True, ol=GREEN)
    # ---- 1 280 000 ----
    a = fade(S('otg') - .1, S('siz') - .1)
    if a > 0:
        ctr(d, 160, "2026, 11 OYDA", PM(90, 'Black'), CREAM, a, sw=5); ctr(d, 275, "o'zbekistonliklar Qozog'istonga", PM(46, 'ExtraBold'), GOLD, a, sw=4)
        u = ease((t - S('mln') + .2) / 1.4); v = int(1280000 * u / 1000) * 1000 if u < 1 else 1280000
        s = f"{v:,}".replace(',', ' ')
        ctr(d, 1180, s, PM(160, 'Black'), GOLD, int(a * clip((t - S('mln') + .3) / .2)), sw=8); ctr(d, 1370, "MARTA BORGAN", PM(80, 'Black'), CREAM, int(a * clip((t - S('marta') + .1) / .2)), sw=5)
        lab(69.24, 41.31, "Toshkent", S('otg'), S('siz') - .1, PM(40, 'ExtraBold'), dy=40)
    # ---- savol ----
    if S('siz') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('siz') + .05) / .3)); ctr(d, 165, "QOZOG'ISTONGA", PM(100, 'Black'), CREAM, a, sw=5); ctr(d, 285, "BORASIZMI?", PM(110, 'Black'), GOLD, a, sw=5)
        flag(im, 'KAZ', W / 2, 460, 220, a, t)
        if S('izoh') - .2 < t < S('saq') - .1: card(d, W / 2, 1400, "IZOHDA YOZING", S('izoh') - .2, t, int(255 * clip((t - S('izoh') + .2) / .25)), PM(56, 'Black'), cx=True)
        if S('saq') - .1 < t < S('obuna') - .1: card(d, W / 2, 1400, "DO'STINGIZGA YUBORING", S('saq') - .1, t, int(255 * clip((t - S('saq') + .1) / .25)), PM(52, 'Black'), cx=True)
        if t > S('obuna') - .1: card(d, W / 2, 1400, "ERTAGA: COBALT KIMGA QIMMAT?", S('obuna') - .1, t, int(255 * clip((t - S('obuna') + .1) / .25)), PM(50, 'Black'), **RB)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: QR Hukumati qarori №890, 10.10.2026 (kapital.kz, airpress.kz); Milliy statistika qo'mitasi, yan–noy 2026", font=PM(19, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 88), "Sentinel-2 cloudless 2024 © EOX · Natural Earth", font=PM(18, 'Medium'), fill=(255, 255, 255, 140))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .85 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi)
        for s, y, f, col in (("BIZ VS QO'SHNILAR #2", 700, PM(40, 'SemiBold'), GOLD), ("@xu11as", 765, PM(130, 'ExtraBold'), CREAM), ("OBUNA BO'LING — ERTAGA: COBALT KIMGA QIMMAT?", 950, PM(34, 'ExtraBold'), GOLD)):
            d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=tuple(int(c * k) for c in col))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640), interpolation=cv2.INTER_AREA) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
