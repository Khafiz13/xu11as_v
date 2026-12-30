#!/usr/bin/env python3
"""Jarimalar — Biz va qo'shnilar 1-qism — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, os, cv2, numpy as np, shapefile
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/ep_jarima/'; OUT = D + 'out'; NE = D + 'ne/'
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
K = dict(biz=T('bizda'), xul=T('Xullas'))
K['tel'] = T('Rulda', K['xul']); K['uz1'] = T('bir', K['tel']); K['kz1'] = T("Qozog'istonda", K['tel']); K['kg1'] = T("Qirg'izistonda", K['tel']); K['ru1'] = T('Rossiyada', K['tel'])
K['tez'] = T('Tezlikni'); K['uz2'] = T('ikki', K['tez']); K['ru2'] = T('Rossiyada', K['tez']); K['d20'] = T('Deyarli', K['ru2'])
K['kam'] = T('Lekin'); K['uz3'] = T('ikki', K['kam']); K['kz3'] = T("Qozog'istonda", K['kam']); K['b2'] = T('Bizdan', K['kam'])
K['oxir'] = T('Oxirgi'); K['izoh'] = T('Izohda'); K['saq'] = T('Saqlab'); K['obuna'] = T('Obuna', K['saq']); K['yak'] = T('Yakshanba')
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
V_UZ = (64.6, 40.0, 2300, .15); V_ALL = (72.0, 47.0, 5200, .08); V_RU = (80.0, 50.0, 7000, .04)
KEYS = [(0, 78.0, 49.0, 6900, .04), (S('xul') - .2, 76.0, 48.0, 6400, .05), (S('xul') + .8, *V_ALL), (S('tel') + .6, *V_UZ), (S('kz1') + .6, 68.0, 46.0, 4200, .1),
        (S('ru1') + .8, *V_RU), (S('tez') + .8, *V_UZ), (S('ru2') + .8, *V_RU), (S('kam') + .5, 66.0, 44.0, 3400, .1), (S('kz3') + .8, 68.0, 47.0, 4300, .1),
        (S('oxir') + .8, 64.6, 41.0, 2200, .15), (DUR, 64.6, 41.0, 1950, .15)]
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
NUMS = [(["bir", "million", "uch", "yuz", "yigirma", "ming"], "1,32 mln"), (["besh", "yuz", "to'qson", "ming."], "590 ming."), (["besh", "yuz", "to'qson", "ming"], "590 ming"),
        (["to'rt", "yuz", "yigirma", "ming."], "420 ming."), (["ikki", "yuz", "yigirma", "besh", "ming."], "225 ming."), (["yigirmadan", "qirq"], "20–40"), (["ikki", "million", "ikki", "yuz", "ming."], "2,2 mln."),
        (["yuz", "o'n", "ikki", "ming."], "112 ming."), (["ikki", "yuz", "yigirma", "ming,"], "220 ming,"), (["olti", "baravar"], "6 baravar"), (["yigirma", "baravar"], "20 baravar"), (["ikki", "baravardan"], "2 baravardan"), (["to'rt", "davlatning"], "4 davlatning")]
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
KEYW = {'bizda', 'rossiyadagidan', "qirg'izistonda", "qozog'istonda", 'rossiyada', 'izohda', 'obuna', 'telefon', 'tezlikni', 'kamar', 'jarima', 'cobalt'}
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

SERIYA = ("BIZ VA QO'SHNILAR", 1)  # masalan ("BIZ VA QO'SHNILAR", 1) — seriya qismlarida to'ldiriladi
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
FL = {k: Image.open(D + f'flags/{k}.png').convert('RGB') for k in ('UZB', 'KGZ', 'KAZ', 'RUS')}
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
    RC = (50, 50, 205); kKZ = win(S('kz1') - .1, S('kg1') - .1) + win(S('kz3') - .1, S('b2') + 1.5)
    kKG = win(S('kg1') - .1, S('ru1') - .1); kRU = win(-.5, S('xul') - .1) + win(S('ru1') - .1, S('tez') - .1) + win(S('ru2') - .1, S('kam') - .1)
    CK = (('KAZ', kKZ), ('KGZ', kKG), ('RUS', kRU))
    for g, k in CK: tint([GU[g]], RC, .5 * k)
    tint([GU['UZB']], BL, (.5 + .05 * math.sin(t * 4)) * ease((t + .4) / .4))
    A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
    O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    def outline(g, col, k, w=4):
        if k <= 0: return
        for p in polys(g):
            pts = np.clip(Pn(Tx, M, p.exterior.coords), -6000, 6000); n = max(2, int(len(pts) * k))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, w, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, col, 5, cv2.LINE_AA)
    for g, k in CK: outline(GU[g], (70, 70, 245), k, 4)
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
    if a > 0 and not (OBUNA and OBUNA[0] - .1 < t < OBUNA[1] + .15):
        ctr(d, 175, "RULDA TELEFON", PM(98, 'Black'), CREAM, a, sw=5); ctr(d, 290, "uchun jarima", PM(54, 'ExtraBold'), GOLD, a, sw=4)
        for i, (iso, nm, v, col) in enumerate((('UZB', "BIZDA", "1,32 MLN", GOLD), ('RUS', "ROSSIYADA", "225 MING", CREAM))):
            cx = 290 + i * 500; aa = int(a * clip((t - .15 - i * .35) / .25))
            flag(im, iso, cx, 390, 170, aa, t); ctr(d, 530, nm, PM(46, 'Black'), CREAM, aa, cx, 4); ctr(d, 590, v, PM(80, 'Black'), col, aa, cx, 6)
        a2 = int(a * clip((t - .9) / .25))
        if a2: z = 1.25 - .25 * ease((t - .9) / .3); ctr(d, 720, "×6", PM(int(260 * z), 'Black'), RED2, a2, sw=8); ctr(d, 1010, "BIZDA KO'P", PM(int(84 * z), 'Black'), RED2, a2, sw=5)
    # intro
    a = fade(S('xul'), S('tel') - .1)
    if a > 0:
        ctr(d, 175, "JARIMALAR", PM(110, 'Black'), CREAM, a, sw=5); ctr(d, 300, "so'mda, chegirmasiz, to'liq summa", PM(42, 'SemiBold'), GOLD, a, sw=3)
        for i, iso in enumerate(('UZB', 'KAZ', 'KGZ', 'RUS')): flag(im, iso, 270 + i * 180, 410, 140, int(a * clip((t - S('xul') - .2 - i * .15) / .2)), t)
    def bars(items, p0, p1, mx, vmax, hw=95):
        a = fade(p0, p1); base = 1330
        for cx, nm, v, lbl, t0, col, iso in items:
            u = ease((t - t0) / .6); hgt = max(8, mx * v / vmax) * u
            if a > 0 and u > 0:
                d.rounded_rectangle([cx - hw, base - hgt, cx + hw, base], 14, fill=col + (int(a * .92),), outline=(255, 255, 255, a), width=3); ctr(d, base - hgt - 70, lbl, PM(46, 'Black'), CREAM, int(a * clip(u * 2 - 1)), cx, 5)
            at_ = int(a * clip((t - p0) / .3)); ctr(d, base + 18, nm, PM(40, 'Black'), CREAM, at_, cx, 4)
            if iso: flag(im, iso, cx, base - hgt - 150, 100, int(a * clip(u * 2 - 1)), t)
    def scene(t0, t1, big, small, items, vmax, card_=None):
        a = fade(t0, t1)
        if a <= 0: return
        ctr(d, 175, big, PM(96 if len(big) < 14 else 80, 'Black'), CREAM, a, sw=5); ctr(d, 295, small, PM(42, 'SemiBold'), GOLD, a, sw=3)
        bars(items, t0, t1, 560, vmax)
        if card_ and t > card_[0]: card(d, W / 2, 1420, card_[1], card_[0], t, int(a * clip((t - card_[0]) / .2)), PM(50, 'Black'), **RB)
    U = (165, 415, 665, 915)
    scene(S('tel') - .05, S('tez') - .1, "RULDA TELEFON", "jarima, so'mda", ((U[0], "UZB", 1320, "1,32 mln", S('uz1') - .1, GOLD, 'UZB'), (U[1], "KAZ", 587, "590 ming", S('kz1') - .1, RED2, 'KAZ'),
          (U[2], "KGZ", 422, "420 ming", S('kg1') - .1, RED2, 'KGZ'), (U[3], "RUS", 225, "225 ming", S('ru1') - .1, RED2, 'RUS')), 1320, (S('ru1') + 1.2, "BIZDA DEYARLI 6 BARAVAR KO'P"))
    scene(S('tez') - .05, S('kam') - .1, "TEZLIK +20–40", "km/soat oshirish, jarima so'mda", ((U[0], "UZB", 2200, "2,2 mln", S('uz2') - .1, GOLD, 'UZB'), (U[1], "KAZ", 1174, "1,17 mln", S('uz2') + .6, RED2, 'KAZ'),
          (U[2], "KGZ", 422, "420 ming", S('uz2') + .8, RED2, 'KGZ'), (U[3], "RUS", 112, "112 ming", S('ru2') - .1, RED2, 'RUS')), 2200, (S('d20') - .1, "ROSSIYADA ~20 BARAVAR KAM"))
    scene(S('kam') - .05, S('oxir') - .1, "KAMAR TAQMASLIK", "jarima, so'mda", ((U[0], "UZB", 220, "220 ming", S('uz3') - .1, GOLD, 'UZB'), (U[1], "KAZ", 587, "590 ming", S('kz3') - .1, RED2, 'KAZ'),
          (U[2], "KGZ", 141, "140 ming", S('kz3') + 1.0, RED2, 'KGZ'), (U[3], "RUS", 225, "225 ming", S('kz3') + 1.2, RED2, 'RUS')), 600, (S('b2') - .1, "QOZOQLARDA 2 BARAVARDAN KO'P"))
    # savol
    if S('oxir') - .05 < t < END0 + .4:
        a = int(255 * clip((t - S('oxir') + .05) / .3)); ctr(d, 175, "OXIRGI JARIMANGIZ", PM(92, 'Black'), CREAM, a, sw=5); ctr(d, 290, "QANCHA EDI?", PM(100, 'Black'), GOLD, a, sw=5)
        x, y = P(Tx, M, 64.0, 41.6); flag(im, 'UZB', x, y - 40, 170, a, t)
        if S('izoh') - .2 < t < S('saq') - .1: card(d, W / 2, 1400, "IZOHDA YOZING", S('izoh') - .2, t, int(255 * clip((t - S('izoh') + .2) / .25)), PM(56, 'Black'), cx=True)
        if S('saq') - .1 < t < S('obuna') - .1: card(d, W / 2, 1400, "HAYDOVCHI DO'STINGIZGA YUBORING", S('saq') - .1, t, int(255 * clip((t - S('saq') + .1) / .25)), PM(48, 'Black'), cx=True)
        if t > S('obuna') - .1: card(d, W / 2, 1400, "YAKSHANBA: COBALT KIMGA QIMMAT?", S('obuna') - .1, t, int(255 * clip((t - S('obuna') + .1) / .25)), PM(48, 'Black'), **RB)
    seriya_layer(d, t, END0)
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    d.text((50, H - 120), "Manba: MJtK (BHM 440 ming); QZ KoAP (MRP 4 325); KG KoAP; RF KoAP · MB kursi 30.12.2026", font=PM(20, 'Medium'), fill=(255, 255, 255, 170))
    d.text((50, H - 88), "Sentinel-2 cloudless 2024 © EOX · Natural Earth · so'mga o'tkazish — o'z hisobimiz", font=PM(18, 'Medium'), fill=(255, 255, 255, 140))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .85 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi)
        for s, y, f, col in (("BIZ VA QO'SHNILAR · 1-QISM", 700, PM(40, 'SemiBold'), GOLD), ("@xu11as", 765, PM(130, 'ExtraBold'), CREAM), ("OBUNA BO'LING — YAKSHANBA: 2-QISM, COBALT", 950, PM(42, 'ExtraBold'), GOLD)):
            d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=tuple(int(c * k) for c in col))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640), interpolation=cv2.INTER_AREA) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
