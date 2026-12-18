#!/usr/bin/env python3
"""Hidden Origins statistik xarita (viloyat va hayot) — template.
Edit only the SPEC block for a new topic: values per region, hook pair, beats keyed to narration words.
Needs: out/wt.json ([[start,end,word],...]), uz.png/.geo (z7 53–76E 34–48.5N), tash.png/.geo (z9 68.2–71.6E 39.9–42.4N), ne/ (NE 10m admin0 + admin1).
"""
import math, sys, json, os, cv2, numpy as np, shapefile
from shapely.geometry import shape
from shapely.ops import unary_union
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'
INT = '/usr/share/fonts/opentype/inter/'
def PM(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))
CREAM = (246, 238, 224); GOLD = (255, 196, 70); NAVY = (14, 20, 34); RED = (226, 64, 60); GREEN = (70, 200, 120)

# ======================= SPEC (edit per topic) =======================
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
SERIES = "HIDDEN ORIGINS · VILOYATLAR"
HOOK = ["TOSHKENT −6 576 BOLA", "VILOYAT +3 910 BOLA"]          # two hook lines (2nd in gold)
UNIT_NOTE = "Tug'ilganlar soni · yanvar–sentabr 2026 vs 2025"
SOURCE = "Manba: Milliy statistika qo'mitasi, yanvar–sentabr 2025 va 2026"
# value per region (NE admin-1 key) -> % change
VAL = {'TashCity': -13.8, 'Karakalpakstan': -7.6, 'Khorezm': -6.6, 'Navoi': -5.7, 'Namangan': -4.7, 'Bukhoro': -4.3, 'Ferghana': -4.3, 'Samarkand': -4.2,
       'Andijon': -3.6, 'Kashkadarya': -3.5, 'Sirdaryo': -3.2, 'Jizzakh': -2.1, 'Surkhandarya': -2.0, 'Tashkent': 8.0}
UZN = {'TashCity': 'TOSHKENT SH.', 'Tashkent': 'TOSHKENT VIL.', 'Karakalpakstan': "QORAQALPOG'ISTON", 'Khorezm': 'XORAZM', 'Navoi': 'NAVOIY', 'Namangan': 'NAMANGAN',
       'Bukhoro': 'BUXORO', 'Ferghana': "FARG'ONA", 'Samarkand': 'SAMARQAND', 'Andijon': 'ANDIJON', 'Kashkadarya': 'QASHQADARYO', 'Sirdaryo': 'SIRDARYO',
       'Jizzakh': 'JIZZAX', 'Surkhandarya': 'SURXONDARYO'}
def fmtv(v): return ('+' if v > 0 else '−') + f"{abs(v):.1f}".replace('.', ',') + '%'
K = dict(xul=T('Xullas'), butun=T('Butun'), eng=T('Eng', 16), q=T("Qoraqalpog'iston"), x=T('Xorazm'), on=T("O'n", 22.5), faqat=T('faqat'), tv=T('Toshkent', 25.5),
         sh=T('Shahar'), siz=T('Sizningcha'), yosh=T('Yosh'), izoh=T('Izohda'), saq=T('Saqlab'))
S = K.__getitem__
VEND = WT[-1][1]; DUR = round(VEND + 1.8, 2); END0 = VEND + .3
# camera keys (t, lon, lat, width_km); 'tash' views use the z9 mosaic automatically when they fit
V_TASH = (69.45, 41.05, 330); V_UZ = (64.6, 41.2, 1520)
KEYS = [(0, 69.3, 41.15, 420), (S('xul') - .2, *V_TASH), (S('butun') - .3, 69.0, 41.0, 600), (S('butun') + 1.3, *V_UZ), (S('sh') - .3, 64.8, 41.2, 1500),
        (S('sh') + 1.3, *V_TASH), (DUR, 69.45, 41.08, 360)]
# ======================================================================

# ---------- regions ----------
r = shapefile.Reader(D + 'ne/ne_10m_admin_1_states_provinces.shp'); fl = [f.name for f in r.fields[1:]]
REG = {}
for sr in r.iterShapeRecords():
    d = dict(zip(fl, sr.record))
    if d['adm0_a3'] != 'UZB': continue
    n = d['name']
    if n == 'Tashkent': n = 'TashCity' if d['latitude'] > 41.3 else 'Tashkent'
    g = shape(sr.shape.__geo_interface__)
    REG[n] = dict(g=g, c=(d['longitude'], d['latitude']))
REG['TashCity']['c'] = (69.27, 41.31)
LBLPOS = {'UZ': {'Karakalpakstan': (59.5, 43.6), 'Navoi': (64.2, 42.3), 'Tashkent': (70.4, 42.6), 'TashCity': (68.6, 40.4), 'Bukhoro': (63.6, 40.0), 'Kashkadarya': (66.2, 38.6)},
          'TS': {'TashCity': (68.7, 41.6), 'Tashkent': (70.25, 41.55)}}
def polys(g): return list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]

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
def dark(img):  # Hidden Origins dark grade
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= .55
    o = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
    return cv2.convertScaleAbs(o, alpha=.62, beta=-6)
def build(Tx):
    base = dark(Tx.img); lw = 1 if Tx.k < 256 * 2 ** 8 else 2
    for p in polys(REG_UZ):
        cv2.polylines(base, [np.int32(Tx.pts(p.exterior.coords) * 4)], True, (200, 210, 220), lw + 1, cv2.LINE_AA, 2)
    for n, R in REG.items():
        for p in polys(R['g']): cv2.polylines(base, [np.int32(Tx.pts(p.exterior.coords) * 4)], True, (120, 130, 140), lw, cv2.LINE_AA, 2)
    pyr = [base]
    for _ in range(2): pyr.append(cv2.pyrDown(pyr[-1]))
    return pyr
REG_UZ = unary_union([R['g'] for R in REG.values()])
UZ = Tex('uz'); TS = Tex('tash'); PY = {'UZ': build(UZ), 'TS': build(TS)}

def cam(t):
    for a, b in zip(KEYS, KEYS[1:]):
        if t <= b[0]:
            m = min(1.6, b[0] - a[0]); u = ease((t - (b[0] - m)) / m) if m > 0 else 1
            lw = math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(lw)
    return KEYS[-1][1:]
def view(t):
    lon, lat, wkm = cam(t)
    for Tx, key in ((TS, 'TS'), (UZ, 'UZ')):
        cx, cy = Tx.px(lon, lat); kmpx = 40075 * math.cos(math.radians(lat)) / Tx.k; wb = wkm / kmpx; hb = wb * H / W
        if key == 'UZ' or (cx - wb / 2 > 0 and cy - hb * .5 > 0 and cx + wb / 2 < Tx.w and cy + hb * .5 < Tx.h):
            s = W / wb; M = np.float64([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
            lvl = 0 if s > .55 else 1 if s > .28 else 2
            return Tx, key, M, lvl, s
def P(Tx, M, lon, lat): x, y = Tx.px(lon, lat); return np.array([M[0, 0] * x + M[0, 2], M[1, 1] * y + M[1, 2]])
def Pn(Tx, M, coords): q = Tx.pts(coords); return np.stack([M[0, 0] * q[:, 0] + M[0, 2], M[1, 1] * q[:, 1] + M[1, 2]], 1)

def colv(v):  # diverging: red decline, green growth
    if v >= 0: return (90, 200, 110)
    u = clip(abs(v) / 14); a, b = np.array((250, 200, 120)), np.array((215, 45, 50)); return tuple(int(x) for x in a + (b - a) * u)

# ---------- subtitles ----------
NUMS = [(["olti", "yarim", "ming"], "6,5 ming"), (["to'rt", "mingga"], "4 mingga"), (["yigirma", "olti", "mingga"], "26 mingga"), (["o'n", "to'rt", "foizga"], "14 foizga"),
        (["sakkiz", "foiz."], "8 foiz."), (["o'n", "to'rt", "hududdan"], "14 hududdan")]
def build_subs():
    out = []; i = 0
    while i < len(WT):
        hit = None
        for seq, rep in NUMS:
            if [x[2].lower() for x in WT[i:i + len(seq)]] == seq: hit = (seq, rep); break
        if hit: out.append([WT[i][0], WT[i + len(hit[0]) - 1][1], hit[1]]); i += len(hit[0]); continue
        out.append(list(WT[i])); i += 1
    lines, cur = [], []
    for w in out:
        cur.append(w)
        if len(cur) >= 4 or sum(len(x[2]) for x in cur) > 24 or w[2][-1] in '.?!:,': lines.append(cur); cur = []
    if cur: lines.append(cur)
    return lines
SUBS = build_subs()
KEYW = {'toshkentda', 'toshkent', 'viloyatda', 'viloyati,', "qoraqalpog'iston", 'xorazm.', 'kamaydi.', 'oshdi:', 'qarama-qarshi.', 'bittasida', 'yosh', 'oilalar'}
SUBF = PM(52, 'ExtraBold')
def subtitle(d, t):
    if t >= END0: return
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .3: line = L
    if not line: return
    words = [(w[2], w[2].lower() in KEYW or any(ch.isdigit() for ch in w[2])) for w in line]
    sp = d.textlength(' ', font=SUBF); tw = sum(d.textlength(w, font=SUBF) for w, _ in words) + sp * (len(words) - 1)
    total = sum(len(w) + 1 for w, _ in words); n = int(total * clip((t - line[0][0] + .05) / .5)); c = 0; x = W / 2 - tw / 2; y = 1560
    for w, hl in words:
        vis = w[:max(0, n - c)]; c += len(w) + 1
        if vis: d.text((x, y), vis, font=SUBF, fill=GOLD if hl else (255, 252, 245), stroke_width=5, stroke_fill=(6, 8, 14))
        x += d.textlength(w, font=SUBF) + sp

def typed(s, t0, t, cps=28): return s[:max(0, int((t - t0) * cps))]
def card(d, x, y, s, t0, t, a, f=None, cx=True, bg=NAVY, ol=GOLD, fg=CREAM):
    f = f or PM(44, 'ExtraBold'); tw = d.textlength(s, font=f)
    if cx: x = x - tw / 2 - 24
    d.rounded_rectangle([x, y, x + tw + 48, y + f.size + 28], 12, fill=bg + (int(a * .94),), outline=ol + (a,), width=3)
    d.text((x + 24, y + 10), typed(s, t0, t, 36), font=f, fill=fg + (a,))

VIG = None
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .55 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2, 0, 1)).astype(np.float32)[..., None]
    Tx, key, M, lvl, s = view(t); f = 2 ** lvl
    img = cv2.warpAffine(PY[key][lvl], (M @ np.diag([f, f, 1]).astype(np.float64)), (W, H), flags=cv2.INTER_LINEAR, borderValue=(16, 16, 18))
    # region fills (quarter res)
    q = 4; ov = np.zeros((H // q, W // q, 3), np.uint8); al = np.zeros((H // q, W // q), np.float32)
    def tint(n, col, k):
        if k <= 0: return
        m = np.zeros((H // q, W // q), np.uint8)
        for p in polys(REG[n]['g']): cv2.fillPoly(m, [np.int32(Pn(Tx, M, p.exterior.coords) / q * 8)], 255, cv2.LINE_AA, 3)
        mf = m.astype(np.float32) / 255 * k; ov[mf > 0] = col[::-1]; al[mf > 0] = mf[mf > 0]
    pulse = .85 + .15 * math.sin(t * 6)
    kHook = 1 - ease((t - S('butun')) / .6)
    tint('Tashkent', colv(VAL['Tashkent']), .6 * ease((t - 3.6) / .5) * max(kHook, ease((t - S('tv')) / .5), ease((t - S('sh')) / .5)) * pulse)
    for n in ('Karakalpakstan', 'Khorezm'): tint(n, colv(VAL[n]), .65 * ease((t - (S('q') if n == 'Karakalpakstan' else S('x'))) / .5))
    order = sorted([n for n in VAL if n not in ('TashCity', 'Tashkent', 'Karakalpakstan', 'Khorezm')], key=lambda n: VAL[n])
    for i, n in enumerate(order): tint(n, colv(VAL[n]), .55 * ease((t - S('on') - i * .12) / .4))
    tint('TashCity', colv(VAL['TashCity']), .85 * ease(t / .5) * max(kHook, ease((t - S('eng')) / .5), ease((t - S('sh')) / .5)) * pulse)
    if al.max() > 0:
        A = cv2.resize(al, (W, H))[..., None]; O = cv2.resize(ov, (W, H), interpolation=cv2.INTER_NEAREST).astype(np.float32)
        img = (img * (1 - A) + (img * .25 + O * .75) * A).astype(np.uint8)
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def rlabel(n, t0, t1=99, big=False):
        if not (t0 < t < t1): return
        a = int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3)); lo, la = LBLPOS['TS' if cam(t)[2] < 800 else 'UZ'].get(n, REG[n]['c']); x, y = P(Tx, M, lo, la)
        f1 = PM(40 if big else 30, 'ExtraBold'); f2 = PM(64 if big else 40, 'Black'); s1, s2 = UZN[n], fmtv(VAL[n])
        w = max(d.textlength(s1, font=f1), d.textlength(s2, font=f2))
        x = min(max(x, w / 2 + 30), W - w / 2 - 30)
        d.text((x - d.textlength(s1, font=f1) / 2, y - f1.size - f2.size / 2 - 6), s1, font=f1, fill=CREAM + (a,), stroke_width=4, stroke_fill=(6, 8, 14, a))
        d.text((x - d.textlength(s2, font=f2) / 2, y - f2.size / 2), s2, font=f2, fill=(colv(VAL[n]) if VAL[n] < 0 else GREEN) + (a,), stroke_width=5, stroke_fill=(6, 8, 14, a))
    # header
    if t < END0:
        d.text((60, 120), SERIES, font=PM(30, 'Bold'), fill=GOLD + (220,))
    if t < S('xul') + .3:
        a = int(255 * clip((S('xul') + .3 - t) / .3))
        d.text((60, 170), typed(HOOK[0], .1, t, 22), font=PM(78, 'Black'), fill=(255, 120, 110, a), stroke_width=4, stroke_fill=(6, 8, 14, a))
        d.text((60, 265), typed(HOOK[1], 3.6, t, 22), font=PM(78, 'Black'), fill=(120, 230, 150, a), stroke_width=4, stroke_fill=(6, 8, 14, a))
        rlabel('TashCity', .3, S('xul') + .3, True); rlabel('Tashkent', 3.7, S('xul') + .3, True)
    if S('xul') - .1 < t < S('butun') - .1:
        a = int(255 * clip((t - S('xul')) / .3) * clip((S('butun') - .1 - t) / .3))
        card(d, W / 2, 200, "RASMIY STATISTIKA", S('xul'), t, a, PM(52, 'Black'))
        card(d, W / 2, 320, UNIT_NOTE, S('xul') + .4, t, a, PM(30, 'Bold'))
    if S('butun') - .1 < t < S('sh') - .1:
        a = int(255 * clip((t - S('butun')) / .3) * clip((S('sh') - .1 - t) / .3))
        v = int(26000 * ease((t - S('butun') - .3) / 1.3))
        d.text((60, 170), "O'ZBEKISTON", font=PM(44, 'ExtraBold'), fill=CREAM + (a,))
        d.text((60, 225), f"−{v:,}".replace(',', ' ') + " BOLA", font=PM(96, 'Black'), fill=(255, 120, 110, a), stroke_width=4, stroke_fill=(6, 8, 14, a))
        if t > S('eng') - .1: rlabel('TashCity', S('eng'), S('sh') - .1, True)
        if t > S('q') - .1: rlabel('Karakalpakstan', S('q'), S('sh') - .1)
        if t > S('x') - .1: rlabel('Khorezm', S('x'), S('sh') - .1)
        if t > S('faqat') - .2:
            card(d, W / 2, 400, "14 HUDUDDAN FAQAT 1 TASIDA O'SISH", S('faqat') - .2, t, int(a * clip((t - S('faqat') + .2) / .3)), PM(36, 'ExtraBold'), ol=GREEN)
            rlabel('Tashkent', S('tv'), S('sh') - .1, True)
    if S('sh') - .1 < t < END0:
        a = int(255 * clip((t - S('sh')) / .3))
        rlabel('TashCity', S('sh') + .8, END0, True); rlabel('Tashkent', S('sh') + 1.1, END0, True)
        if t > S('siz') - .1:
            card(d, W / 2, 1120, "SIZNINGCHA, SABABI NIMA?", S('siz'), t, a, PM(50, 'Black'))
        if t > S('yosh') - .1:
            card(d, W / 2, 1240, "YOSH OILALAR VILOYATGA KO'CHYAPTIMI?", S('yosh'), t, a, PM(34, 'ExtraBold'), ol=GREEN)
        if t > S('izoh') - .1: d.text((W / 2 - d.textlength("IZOHDA YOZING ↓", font=PM(48, 'ExtraBold')) / 2, 1345), typed("IZOHDA YOZING ↓", S('izoh'), t), font=PM(48, 'ExtraBold'), fill=GOLD + (a,), stroke_width=3, stroke_fill=(6, 8, 14, a))
        if t > S('saq') - .1: card(d, W / 2, 1430, "📌 SAQLANG · DO'STINGIZGA YUBORING".replace('📌 ', ''), S('saq'), t, int(255 * clip((t - S('saq') + .1) / .3)), PM(36, 'ExtraBold'), bg=(170, 30, 30), ol=(255, 255, 255))
    subtitle(d, t)
    d.text((60, H - 84), SOURCE, font=PM(18, 'Medium'), fill=(255, 255, 255, 150))
    d.text((60, H - 60), "Sentinel-2 cloudless 2024 © EOX · Natural Earth", font=PM(16, 'Medium'), fill=(255, 255, 255, 120))
    d.text((W - 190, H - 84), "@xu11as", font=PM(26), fill=(255, 255, 255, 210))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .78 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi); a = int(255 * k)
        for s_, y, f_, col in ((SERIES, 600, PM(34, 'Bold'), GOLD), ("@xu11as", 660, PM(120, 'ExtraBold'), CREAM)):
            tw = d.textlength(s_, font=f_); d.text((W / 2 - tw / 2, y), s_, font=f_, fill=col + (a,))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
