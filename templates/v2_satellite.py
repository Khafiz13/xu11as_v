#!/usr/bin/env python3
"""Vaxon yo'lagi — Version 2 (vivid satellite, region overlays, navy/gold cards)."""
import math, sys, json, cv2, numpy as np, shapefile
from shapely.geometry import shape, box, LineString
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = '/home/claude/vax/'; OUT = D + 'out'; NE = D + 'ne/'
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
K = dict(xit=T('Xitoyga'), xul=T('Xullas'), vax=T('Vaxon'), uzun=T('Uzunligi'), tor=T('tor'), asr=T("O'n", 11), imp=T('imperiya'), ros=T('Rossiya'), biz=T('bizning'),
         bri=T('Britaniya'), teg=T('tegmasligini'), y95=T('Ming'), ing=T('ingichka'), shim=T('shimolda'), jan=T('janubda'), oxi=T("Yo'lakning"), yag=T('yagona'), q92=T("to'qson", 34),
         qiz=T("qizig'i"), tol=T('Tolibon'), b121=T('bir', 42), lek=T('Lekin'), siz=T('Sizningcha'), izoh=T('Izohda'), obuna=T('Obuna'))
S = K.__getitem__

# ---------- geodata ----------
r = shapefile.Reader(NE + 'ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
G = {}
for sr in r.iterShapeRecords():
    d = dict(zip(fl, sr.record)); g = shape(sr.shape.__geo_interface__)
    if g.bounds[2] < 30 or g.bounds[0] > 110 or g.bounds[3] < 0 or g.bounds[1] > 60: continue
    G.setdefault(d['ADM0_A3'], []).append(g.simplify(.004))
def polys(g): return list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
GU = {k: unary_union(v) for k, v in G.items()}
AFG = GU['AFG']; CHN = GU['CHN']
WAK = max(polys(AFG.intersection(box(71.55, 35.5, 76, 39))), key=lambda p: p.area)
RUS_T = ['UZB', 'TJK', 'KGZ', 'TKM', 'KAZ']; BRIT = ['PAK', 'IND', 'BGD', 'KAS'] + [k for k in GU if k in ('KAB',)]
CHN_LINE = WAK.exterior.intersection(CHN.buffer(.02))
def lines(g):
    if g.is_empty: return []
    if g.geom_type == 'LineString': return [np.array(g.coords)]
    return [np.array(x.coords) for x in getattr(g, 'geoms', []) if x.geom_type == 'LineString']
CHN_SEGS = lines(CHN_LINE)
# narrowest N-S width of the corridor (western part), by NE geometry
best = None
for lon in np.arange(71.75, 73.4, .02):
    seg = WAK.intersection(LineString([(lon, 35.5), (lon, 39)]))
    for s in ([seg] if seg.geom_type == 'LineString' else getattr(seg, 'geoms', [])):
        if s.geom_type != 'LineString': continue
        (x0, y0), (x1, y1) = s.coords[0], s.coords[-1]; km = abs(y1 - y0) * 111
        if km > 10 and (best is None or km < best[0]): best = (km, (x0, y0), (x1, y1))
NARROW = best
ISH, TIP = (71.62, 36.72), (75.0, 37.35)
ROAD = [(73.38, 36.86), (73.55, 36.95), (73.75, 37.02), (73.98, 37.06), (74.2, 37.1), (74.42, 37.12), (74.6, 37.11), (74.66, 37.10)]  # Broghil -> Wakhjir (taxminiy)
WAKHJIR = (74.66, 37.10)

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
    base = vivid(Tx.img); lw = 1 if Tx.k < 256 * 2 ** 9 else 2
    for code, ps in G.items():
        for p in ps:
            for q in polys(p): cv2.polylines(base, [np.int32(Tx.pts(q.exterior.coords) * 4)], True, (225, 232, 240), lw, cv2.LINE_AA, 2)
    pyr = [base]
    for _ in range(2): pyr.append(cv2.pyrDown(pyr[-1]))
    return pyr
CA = Tex('wide'); NV = Tex('wak'); PY = {'CA': build(CA), 'NV': build(NV)}

# ---------- camera (lon, lat, width km, tilt) ----------
V_WAK = (73.0, 37.0, 560, .22); V_WIDE = (70.0, 33.5, 3300, .15); V_BUF = (72.6, 37.1, 820, .2); V_END = (74.4, 37.15, 300, .22)
KEYS = [(0, 68.5, 38.5, 2600, .15), (S('xit') - .3, 72.5, 37.2, 900, .2), (S('xul') + .3, *V_WAK), (S('asr') - .2, 73.0, 37.0, 600, .22), (S('asr') + 1.4, *V_WIDE),
        (S('y95') - .2, 70.5, 34.0, 3000, .15), (S('y95') + 1.6, *V_BUF), (S('oxi') - .2, 72.8, 37.1, 760, .2), (S('oxi') + 1.4, *V_END), (S('qiz') - .2, 74.4, 37.1, 320, .22),
        (S('qiz') + 1.4, 74.0, 37.0, 420, .22), (S('siz') - .2, 74.1, 37.0, 400, .22), (S('siz') + 1.4, 73.2, 37.0, 640, .2), (DUR, 73.2, 37.0, 600, .2)]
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
NUMS = [(["uch", "yuz", "ellik", "kilometr,"], "350 km,"), (["o'n", "uch", "kilometr."], "13 km."), (["o'n", "to'qqizinchi", "asrda"], "19-asrda"),
        (["ming", "sakkiz", "yuz", "to'qson", "beshinchi", "yilda"], "1895-yilda"), (["to'qson", "ikki", "kilometr."], "92 km."),
        (["ikki", "ming", "yigirma", "oltinchi", "yil", "to'rtinchi", "oktabrda"], "2026-yil 4-oktabrda"), (["bir", "yuz", "yigirma", "bir", "kilometr"], "121 km")]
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
KEYW = {'vaxon', 'xitoyga', 'xitoy', 'barmoqdek', 'imperiya', 'rossiya', 'britaniya', 'bizning', 'tojikiston,', 'pokiston.', 'tolibon', 'yagona', 'ochmayapti.', 'obuna', 'ingichka', 'atigi'}
SUBF = PM(48, 'Bold')
def subtitle(d, t):
    if t >= END0: return
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .3: line = L
    if not line: return
    words = [(w[2], w[2].lower() in KEYW or clean(w[2]) in KEYW or any(ch.isdigit() for ch in w[2])) for w in line]
    sp = d.textlength(' ', font=SUBF); tw = sum(d.textlength(w, font=SUBF) for w, _ in words) + sp * (len(words) - 1)
    total = sum(len(w) + 1 for w, _ in words); n = int(total * clip((t - line[0][0] + .05) / .55)); c = 0; x = W / 2 - tw / 2; y = 1590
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

VIG = None
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2, 0, 1)).astype(np.float32)[..., None]
        top = np.clip(np.arange(H) / 520, 0, 1) * .45 + .55; VIG = VIG * top[:, None, None].astype(np.float32)
    Tx, key, M, lvl, wkm = view(t); f = 2 ** lvl
    img = cv2.warpPerspective(PY[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderValue=(22, 24, 28))
    # dynamic tints at quarter res
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def tint(geoms, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for g in geoms:
            for p in polys(g):
                cv2.fillPoly(m, [np.int32(Pn(Tx, M, p.exterior.coords) / q * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col; np.maximum(al, mf, out=al)
    kR = ease((t - S('ros')) / .8) * (1 - ease((t - S('y95') - .6) / 1.0)); kB = ease((t - S('bri')) / .8) * (1 - ease((t - S('y95') - .6) / 1.0))
    tint([GU[c] for c in RUS_T if c in GU], (50, 50, 200), .5 * kR); tint([GU[c] for c in BRIT if c in GU], (170, 90, 30), .5 * kB)
    kU = ease((t - S('biz')) / .5) * (1 - ease((t - S('bri') - .4) / .6)); tint([GU['UZB']], (60, 200, 250), .55 * kU)
    kTP = ease((t - S('shim')) / .5) * (1 - ease((t - S('oxi')) / .6)); tint([GU['TJK']], (50, 50, 200), .32 * kTP)
    kPK = ease((t - S('jan')) / .5) * (1 - ease((t - S('oxi')) / .6)); tint([GU['PAK']], (170, 90, 30), .32 * kPK)
    kW = (.5 * ease((t - .8) / .8) * (1 - .45 * ease((t - S('asr')) / .6)) + .3 * ease((t - S('y95')) / .8)) * (1 - .65 * ease((t - S('oxi')) / .8))
    pulse = .85 + .15 * math.sin(t * 5)
    tint([WAK], (40, 40, 215) if t < S('y95') else (60, 190, 245), min(.62, kW * pulse))
    if al.max() > 0:
        A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
        O = cv2.GaussianBlur(O, (0, 0), 1.2); img = (img * (1 - A) + (img * .35 + O * .65) * A).astype(np.uint8)
    glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    # corridor outline draw-on
    kO = ease((t - .9) / 1.6) * (1 - .7 * ease((t - S('oxi')) / .8))
    if kO > 0:
        pts = Pn(Tx, M, WAK.exterior.coords); n = max(2, int(len(pts) * kO)); col = (70, 70, 240) if t < S('y95') else (80, 200, 250)
        cv2.polylines(img, [np.int32(pts[:n] * 4)], False, col, 4, cv2.LINE_AA, 2)
        if kO > .5: cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, tuple(int(c * kO) for c in col), 5, cv2.LINE_AA)
    # empire arrows converging
    kA = ease((t - S('teg') + .3) / 1.6) * (1 - ease((t - S('y95') - .4) / .6))
    if kA > 0:
        for a_, col in (((68.5, 41.0), (60, 60, 230)), ((72.0, 31.5), (200, 120, 40))):
            b_ = np.array(a_) + (np.array((72.6, 37.0)) - np.array(a_)) * (.82 * kA); pa, pb = P(Tx, M, *a_), P(Tx, M, *b_)
            cv2.line(img, tuple(np.int32(pa * 4)), tuple(np.int32(pb * 4)), col, 14, cv2.LINE_AA, 2)
            v = (pb - pa) / (np.linalg.norm(pb - pa) + 1e-6); nrm = np.array([-v[1], v[0]])
            cv2.fillPoly(img, [np.int32(np.array([pb + v * 36, pb - v * 10 + nrm * 30, pb - v * 10 - nrm * 30]) * 4)], col, cv2.LINE_AA, 2)
    # China border segment
    kC = ease((t - S('yag') + .2) / 1.0) * (1 - ease((t - S('siz')) / .6))
    if kC > 0:
        for sg in CHN_SEGS:
            pts = Pn(Tx, M, sg); n = max(2, int(len(pts) * kC))
            cv2.polylines(img, [np.int32(pts[:n] * 4)], False, (40, 70, 255), 8, cv2.LINE_AA, 2); cv2.polylines(glow, [np.int32(pts[:n] / 2)], False, (30, 60, 255), 10, cv2.LINE_AA)
    # road (dashes march)
    kRd = ease((t - S('tol')) / 2.4)
    if kRd > 0:
        pts = Pn(Tx, M, np.array(ROAD)); seg = np.cumsum(np.r_[0, np.linalg.norm(np.diff(pts, axis=0), axis=1)]); L = seg[-1] * kRd; off = (t * 40) % 28
        for i in range(len(pts) - 1):
            a_, b_ = pts[i], pts[i + 1]
            if seg[i] >= L: break
            if seg[i + 1] > L: b_ = a_ + (b_ - a_) * (L - seg[i]) / (seg[i + 1] - seg[i])
            cv2.line(img, tuple(np.int32(a_ * 4)), tuple(np.int32(b_ * 4)), (20, 20, 30), 14, cv2.LINE_AA, 2)
            nn = max(1, int(np.linalg.norm(b_ - a_) / 14))
            for j in range(nn):
                if (j + int(off / 14)) % 2 == 0: cv2.line(img, tuple(np.int32((a_ + (b_ - a_) * j / nn) * 4)), tuple(np.int32((a_ + (b_ - a_) * (j + .6) / nn) * 4)), (255, 255, 255), 9, cv2.LINE_AA, 2)
            cv2.line(glow, tuple(np.int32(a_ / 2)), tuple(np.int32(b_ / 2)), (200, 200, 200), 3, cv2.LINE_AA)
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 5), (W, H)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def lab(lo, la, s, t0, t1=99, f=None, col=CREAM, dy=0):
        if t0 < t < t1:
            f = f or PM(40, 'ExtraBold'); a = int(255 * clip((t - t0) / .3) * clip((t1 - t) / .4)); x, y = P(Tx, M, lo, la); tw = d.textlength(s, font=f)
            d.text((x - tw / 2, y - f.size / 2 + dy), typed(s, t0, t, 30), font=f, fill=col + (a,), stroke_width=4, stroke_fill=(10, 12, 18, a * 2 // 3))
    def pin(x, y, a, col=REDR, r=16):
        for k in range(2):
            rr = r + 3 + ((t * 1.2 + k * .5) % 1) * 46; d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=col + (int(a * (1 - (rr - r - 3) / 46)),), width=4)
        d.ellipse([x - r, y - r, x + r, y + r], fill=col + (a,), outline=(250, 240, 230, a), width=3)
    def measure(p0, p1, s, t0, a, off=(0, 0), f=None):
        if a <= 0: return
        A_, B_ = P(Tx, M, *p0), P(Tx, M, *p1); k = ease((t - t0) / .7); B_ = A_ + (B_ - A_) * k
        d.line([tuple(A_), tuple(B_)], fill=(255, 255, 255, a), width=5)
        v = (B_ - A_) / (np.linalg.norm(B_ - A_) + 1e-6); n_ = np.array([-v[1], v[0]]) * 16
        for e in (A_, B_): d.line([tuple(e - n_), tuple(e + n_)], fill=(255, 255, 255, a), width=5)
        if k > .9: m = (A_ + B_) / 2 + np.array(off); card(d, m[0], m[1], s, t0 + .6, t, a, f, cx=True, bg=(250, 250, 250), ol=(250, 250, 250), fg=(20, 20, 26))
    # ---- hook ----
    if t < S('xul') + .1:
        a = int(255 * clip((S('xul') + .1 - t) / .35))
        title(d, t, .1, "AFG'ONISTONNING", "BARMOG'I NEGA XITOYGA TEGADI?", a)
        lab(69.3, 35.6, "AFG'ONISTON", .6, S('xul') + .1); lab(75.9, 37.9, "XITOY", S('xit'), S('xul') + .1, col=(255, 210, 120))
    lab(70.0, 39.4, "TOJIKISTON", S('xul') + .4, S('asr') - .1, PM(34, 'Bold')); lab(73.2, 35.9, "POKISTON", S('xul') + .4, S('asr') - .1, PM(34, 'Bold'))
    if S('xul') - .1 < t < S('asr') - .1:
        a = int(255 * clip((t - S('xul')) / .3) * clip((S('asr') - .1 - t) / .35))
        title(d, t, S('xul'), "VAXON YO'LAGI", "AFG'ONISTON · BADAXSHON", a)
        if t > S('uzun') - .1: measure((71.62, 36.45), (75.0, 37.0), "≈350 KM", S('uzun') - .1, int(a * clip((S('tor') - .3 - t) / .3) if t < S('tor') else 0), (0, 40))
        if t > S('tor') - .2 and NARROW:
            km, p0, p1 = NARROW; measure(p0, p1, "ENG TOR JOYI ≈13 KM", S('tor') - .2, a, (60, -140))
    # ---- empires ----
    if S('asr') - .1 < t < S('y95') - .1:
        a = int(255 * clip((t - S('asr')) / .35) * clip((S('y95') - .1 - t) / .35))
        title(d, t, S('asr'), "19-ASR", "\"KATTA O'YIN\": IKKI IMPERIYA", a)
        lab(62.0, 43.5, "ROSSIYA IMPERIYASI", S('ros'), S('y95') - .1, PM(44, 'ExtraBold'), (255, 190, 180))
        lab(64.0, 41.3, "BIZNING YERLAR", S('biz'), S('bri') + .4, PM(38, 'ExtraBold'), (255, 220, 120), 50)
        lab(76.0, 26.0, "BRITANIYA HINDISTONI", S('bri'), S('y95') - .1, PM(44, 'ExtraBold'), (180, 210, 255))
        if t > S('teg'): card(d, W / 2, 1340, "CHEGARALAR TEGMASIN!", S('teg'), t, int(a * clip((t - S('teg')) / .3)), cx=True, bg=(150, 30, 30), ol=(255, 255, 255))
    # ---- 1895 buffer ----
    if S('y95') - .1 < t < S('oxi') - .1:
        a = int(255 * clip((t - S('y95')) / .35) * clip((S('oxi') - .1 - t) / .35))
        title(d, t, S('y95'), "1895", "BUFER: O'RTAGA AFG'ONISTON YERI", a)
        lab(72.8, 37.05, "BUFER", S('ing'), S('oxi') - .1, PM(46, 'Black'), (255, 225, 130))
        lab(71.0, 38.3, "TOJIKISTON", S('shim'), S('oxi') - .1, PM(42, 'ExtraBold'), (255, 190, 180)); lab(72.6, 35.9, "POKISTON", S('jan'), S('oxi') - .1, PM(42, 'ExtraBold'), (180, 210, 255))
        lab(70.6, 39.05, "(ROSSIYA)", S('shim') + .3, S('oxi') - .1, PM(28, 'SemiBold'), (240, 220, 210)); lab(72.6, 35.62, "(BRITANIYA)", S('jan') + .3, S('oxi') - .1, PM(28, 'SemiBold'), (220, 230, 245))
    # ---- China border ----
    if S('oxi') - .1 < t < S('qiz') - .1:
        a = int(255 * clip((t - S('oxi')) / .35) * clip((S('qiz') - .1 - t) / .35))
        title(d, t, S('oxi'), "YAGONA CHEGARA", "AFG'ONISTON — XITOY", a)
        lab(75.25, 37.35, "XITOY", S('oxi') + .6, S('qiz') - .1, PM(52, 'Black'), (255, 210, 120))
        if t > S('q92') - .2: card(d, W / 2, 1340, "BOR-YO'G'I 92 KM", S('q92') - .2, t, int(a * clip((t - S('q92') + .2) / .3)), PM(56, 'Black'), cx=True)
    # ---- 2026 road ----
    if S('qiz') - .1 < t < S('siz') - .1:
        a = int(255 * clip((t - S('qiz')) / .35) * clip((S('siz') - .1 - t) / .35))
        title(d, t, S('qiz'), "4-OKTABR 2026", "TOLIBON XITOY CHEGARASIGACHA YO'L OCHDI", a)
        lab(73.38, 36.86, "BROG'IL", S('tol'), S('siz') - .1, PM(32, 'Bold'), dy=46)
        if t > S('b121') - .2: card(d, W / 2, 1340, "121 KM YO'L", S('b121') - .2, t, int(a * clip((t - S('b121') + .2) / .3)), PM(56, 'Black'), cx=True)
        if t > S('lek') - .1:  # closed barrier at Wakhjir
            u = clip((t - S('lek') + .1) / .25); x, y = P(Tx, M, *WAKHJIR); aa = int(a * u); sc = 1.5 - .5 * u
            d.rectangle([x - 70 * sc, y - 12 * sc, x + 70 * sc, y + 12 * sc], fill=(220, 40, 40, aa), outline=(255, 255, 255, aa), width=3)
            for k in range(-2, 3): d.rectangle([x + k * 28 * sc - 7 * sc, y - 12 * sc, x + k * 28 * sc + 7 * sc, y + 12 * sc], fill=(255, 255, 255, aa))
            card(d, x, y - 120, "CHEGARA YOPIQ", S('lek'), t, aa, PM(40, 'Black'), cx=True, bg=(170, 30, 30), ol=(255, 255, 255))
        d.text((60, 1520), "Yo'l chizig'i taxminiy", font=PM(22, 'Medium'), fill=(255, 255, 255, int(a * .7)))
    # ---- question ----
    if S('siz') - .1 < t < END0:
        a = int(255 * clip((t - S('siz')) / .35))
        title(d, t, S('siz'), "XITOY CHEGARANI", "OCHADIMI?", a)
        for i, (s, col) in enumerate((("HA", (30, 120, 60)), ("YO'Q", (170, 30, 30)))):
            u = ease((t - S('siz') - .4 - i * .25) / .35); x = W / 2 + (-200 if i == 0 else 200)
            if u > 0: card(d, x, 400 + 40 * (1 - u), s, 0, 99, int(a * u), PM(72, 'Black'), cx=True, bg=col, ol=(255, 255, 255))
        if t > S('izoh') - .1: d.text((W / 2 - d.textlength("IZOHDA YOZING ↓", font=PM(48, 'ExtraBold')) / 2, 560), typed("IZOHDA YOZING ↓", S('izoh'), t, 26), font=PM(48, 'ExtraBold'), fill=GOLD + (a,), stroke_width=3, stroke_fill=(10, 12, 18, a // 2))
        if t > S('obuna') - .3: card(d, W / 2, 1340, "+ OBUNA BO'LING", 0, 99, int(255 * clip((t - S('obuna') + .3) / .3)), PM(54, 'ExtraBold'), cx=True, bg=(170, 30, 30), ol=(255, 255, 255))
    subtitle(d, t)
    d.text((W - 190, H - 90), "@xu11as", font=PM(24), fill=(255, 255, 255, 200))
    d.text((60, H - 90), "Sentinel-2 cloudless 2024 © EOX · Natural Earth · Al Jazeera, TCA", font=PM(16, 'Medium'), fill=(255, 255, 255, 140))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .75 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi); a = int(255 * k)
        for s, y, f, col in (("GEOPOLITIKA", 600, PM(36, 'SemiBold'), GOLD), ("@xu11as", 660, PM(120, 'ExtraBold'), CREAM), ("VAXON YO'LAGI", 840, PM(30), GOLD)):
            tw = d.textlength(s, font=f); d.text((W / 2 - tw / 2, y), s, font=f, fill=col + (a,))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR, 'narrow', NARROW, len(CHN_SEGS)); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
