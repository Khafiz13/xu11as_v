#!/usr/bin/env python3
"""Hidden Origins — asl uslub (KuyovYoshi): iliq sun'iy yo'ldosh + relyef, markazda sarlavha, viloyat 'ko'tariladi',
katta raqam + oq yorliq, katta tilla qator, #reyting, markaziy subtitr, choropleth, @xu11as yakuniy karta.
Topic: Toshkentda tug'ilish (yanvar–sentabr 2025 vs 2026). Edit SPEC for new topics.
Needs: out/wt.json, out/voice2.wav, uz.png/.geo (+uz_dem.npy), tash.png/.geo (+tash_dem.npy), ne/ (NE 10m admin-1)."""
import math, sys, json, os, cv2, numpy as np, shapefile
from shapely.geometry import shape
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'
INT = '/usr/share/fonts/opentype/inter/'
def PM(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def back(u): u = min(1, max(0, u)); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def clip(u): return min(1, max(0, u))
CREAM = (250, 244, 232); GOLD = (255, 205, 90); KEYC = (150, 170, 205)

# ============================== SPEC ==============================
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
K = dict(har=T('har'), xul=T('Xullas'), qirq=T('qirq'), otgan=T("O'tgan"), olti=T('Olti'), butun=T('Butun'), har25=T('har', 21), eng=T('Eng'),
         tv=T('Toshkent', 27), yon=T('shaharning'), tort=T("to'rt", 30), siz=T('Sizningcha'), izoh=T('Izohda'), buni=T('Buni'))
S = K.__getitem__
VEND = WT[-1][1]; DUR = round(VEND + 2.0, 2); END0 = VEND + .25
SOURCE = "Manba: Milliy statistika qo'mitasi · tug'ilganlar soni, yanvar–sentabr 2025 va 2026"
# % change per region (only used for choropleth shade)
VAL = {'TashCity': -13.8, 'Karakalpakstan': -7.6, 'Khorezm': -6.6, 'Navoi': -5.7, 'Namangan': -4.7, 'Bukhoro': -4.3, 'Ferghana': -4.3, 'Samarkand': -4.2,
       'Andijon': -3.6, 'Kashkadarya': -3.5, 'Sirdaryo': -3.2, 'Jizzakh': -2.1, 'Surkhandarya': -2.0, 'Tashkent': 8.0}
V_TASH = (69.75, 41.25, 520); V_CITY = (69.3, 41.25, 190); V_UZ = (65.0, 41.2, 1550)
KEYS = [(0, 69.3, 41.25, 260), (S('xul'), *V_CITY), (S('butun') - .2, 69.25, 41.2, 240), (S('butun') + 1.4, *V_UZ), (S('tv') - .3, 65.2, 41.2, 1500),
        (S('tv') + 1.2, *V_TASH), (DUR, 69.75, 41.25, 500)]
# ==================================================================

r = shapefile.Reader(D + 'ne/ne_10m_admin_1_states_provinces.shp'); fl = [f.name for f in r.fields[1:]]
REG = {}
for sr in r.iterShapeRecords():
    d = dict(zip(fl, sr.record))
    if d['adm0_a3'] != 'UZB': continue
    n = d['name']
    if n == 'Tashkent': n = 'TashCity' if d['latitude'] > 41.3 else 'Tashkent'
    g = shape(sr.shape.__geo_interface__)
    REG[n] = [np.array(p.exterior.coords) for p in (g.geoms if g.geom_type == 'MultiPolygon' else [g]) if p.area > .002]

def merc(lon, lat):
    r_ = np.radians(lat); return lon / 360 + .5, .5 - np.log(np.tan(r_) + 1 / np.cos(r_)) / (2 * math.pi)
class Tex:
    def __init__(self, name):
        z, X0, Y0 = map(int, open(D + name + '.geo').read().split()); img = cv2.imread(D + name + '.png')
        self.k = 256 * 2 ** z; self.x0, self.y0 = X0 / 2 ** z, Y0 / 2 ** z; self.h, self.w = img.shape[:2]
        dem = np.load(D + name + '_dem.npy'); self.img = grade(img, dem, z)
    def px(self, lon, lat):
        x, y = merc(np.asarray(lon, float), np.asarray(lat, float)); return (x - self.x0) * self.k, (y - self.y0) * self.k
def grade(img, dem, z):
    dem = cv2.GaussianBlur(dem, (0, 0), 1.2); mpp = 40075016 * math.cos(math.radians(41)) / (256 * 2 ** z)
    gy, gx = np.gradient(dem, mpp); ex = 3.0
    slope = np.arctan(ex * np.hypot(gx, gy)); asp = np.arctan2(-gx, gy); az, alt = math.radians(315), math.radians(35)
    hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp); hs = np.clip(hs, 0, 1)
    hs = cv2.resize(hs.astype(np.float32), (img.shape[1], img.shape[0]))
    f = img.astype(np.float32) * (.55 + .75 * hs[..., None])
    hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.05
    o = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    o = o * np.array([.86, .97, 1.08]) * .88 + np.array([0, 4, 10])       # warm grade
    return np.clip(o, 0, 255).astype(np.uint8)
UZ = Tex('uz'); TS = Tex('tash')
PYR = {}
for key, Tx in (('UZ', UZ), ('TS', TS)):
    L = [Tx.img]
    for _ in range(2): L.append(cv2.pyrDown(L[-1]))
    PYR[key] = L

def cam(t):
    for a, b in zip(KEYS, KEYS[1:]):
        if t <= b[0]:
            m = min(1.5, b[0] - a[0]); u = ease((t - (b[0] - m)) / m) if m > 0 else 1
            lw = math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u
            return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(lw)
    return KEYS[-1][1:]
def view(t):
    lon, lat, wkm = cam(t)
    for Tx, key in ((TS, 'TS'), (UZ, 'UZ')):
        cx, cy = Tx.px(lon, lat); kmpx = 40075 * math.cos(math.radians(lat)) / Tx.k; wb = wkm / kmpx; hb = wb * H / W
        if key == 'UZ' or (cx - wb / 2 > 0 and cy - hb / 2 > 0 and cx + wb / 2 < Tx.w and cy + hb / 2 < Tx.h):
            s = W / wb; return Tx, key, np.float64([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]]), s
def scr(Tx, M, coords):
    x, y = Tx.px(coords[:, 0], coords[:, 1]); return np.stack([M[0, 0] * x + M[0, 2], M[1, 1] * y + M[1, 2]], 1)

RED = (205, 48, 58); GREEN = (70, 190, 110)
def shade(v):
    if v > 0: return GREEN
    u = clip((abs(v) - 2) / 8); a, b = np.array((255, 190, 90)), np.array((190, 30, 45)); return tuple(int(x) for x in a + (b - a) * u)

# ---------- subtitles (centered, spaced, keywords blue-grey) ----------
NUMS = [(["har", "yetti", "boladan"], "har 7 boladan"), (["to'qqiz", "oyda"], "9 oyda"), (["qirq", "bir", "ming"], "41 ming"), (["qirq", "sakkiz", "ming"], "48 ming"),
        (["olti", "yarim", "ming"], "6,5 ming"), (["har", "yigirma", "beshtadan"], "har 25 tadan"), (["o'n", "to'rt", "hududdan"], "14 hududdan"), (["to'rt", "mingga"], "4 mingga")]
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
        if len(cur) >= 3 or sum(len(x[2]) for x in cur) > 20 or w[2][-1] in '.?!:,': lines.append(cur); cur = []
    if cur: lines.append(cur)
    return lines
SUBS = build_subs()
KEYW = {'toshkentliklar', 'toshkentda', 'kam', 'kam!', 'kamaydi,', 'keskin', 'bittasida', 'ko\'proq', 'viloyati,', 'toshkentlik', 'ko\'chyaptimi?', 'tashlab,'}
SUBF = PM(54, 'ExtraBold')
def subtitle(d, t):
    if t >= END0: return
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .25: line = L
    if not line: return
    sp = d.textlength('  ', font=SUBF); ws = [w[2] for w in line]
    tw = sum(d.textlength(w, font=SUBF) for w in ws) + sp * (len(ws) - 1); x = W / 2 - tw / 2; y = 1440
    for w, (t0, t1, _) in zip(ws, line):
        a = int(255 * clip((t - t0 + .08) / .12))
        if a > 0:
            col = GOLD if any(ch.isdigit() for ch in w) else KEYC if w.lower() in KEYW else (255, 255, 255)
            d.text((x, y), w, font=SUBF, fill=col + (a,), stroke_width=5, stroke_fill=(0, 0, 0, int(a * .8)))
        x += d.textlength(w, font=SUBF) + sp

def ctext(d, y, s, f, col, a, sw=4):
    d.text((W / 2 - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(0, 0, 0, int(a * .7)))
def title(d, t, t0, t1, a1, a2):
    a = int(255 * clip((t - t0) / .25) * clip((t1 - t) / .25))
    if a <= 0: return
    f1 = PM(62, 'Black'); f2 = PM(40, 'ExtraBold')
    while d.textlength(a1, font=f1) > W - 80: f1 = PM(f1.size - 3, 'Black')
    ctext(d, 120, a1, f1, CREAM, a)
    if a2: ctext(d, 120 + f1.size + 14, a2, f2, GOLD, a, 3)
def tag(d, x, y, s, a, f=None, bg=(250, 246, 236), fg=(20, 18, 16)):
    f = f or PM(30, 'ExtraBold'); tw = d.textlength(s, font=f)
    d.rounded_rectangle([x - tw / 2 - 16, y, x + tw / 2 + 16, y + f.size + 16], 6, fill=bg + (a,)); d.text((x - tw / 2, y + 7), s, font=f, fill=fg + (a,))
def bignum(d, x, y, s, a, col=CREAM, size=96):
    f = PM(size, 'Black'); d.text((x - d.textlength(s, font=f) / 2, y - size / 2), s, font=f, fill=col + (a,), stroke_width=6, stroke_fill=(0, 0, 0, int(a * .75)))
def rank(d, s, a): d.text((50, 1300), s, font=PM(84, 'Black'), fill=(255, 255, 255, a), stroke_width=5, stroke_fill=(0, 0, 0, int(a * .7)))

VIG = None
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]; VIG = (1 - .55 * np.clip(((xx - W / 2) / (W * .78)) ** 2 + ((yy - H / 2) / (H * .66)) ** 2, 0, 1)).astype(np.float32)[..., None]
    Tx, key, M, s = view(t); lvl = 0 if s > .55 else 1 if s > .28 else 2; f = 2 ** lvl
    img = cv2.warpAffine(PYR[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    # --- choropleth (flat, under lifts) ---
    kC = ease((t - S('butun') - .6) / 1.2) * (1 - .55 * ease((t - S('eng')) / .6))
    ov = img.copy(); mask = np.zeros((H, W), np.uint8)
    if kC > 0:
        for n, v in VAL.items():
            if n in ('TashCity',): continue
            col = shade(v) if (n != 'Tashkent' or t > S('tv')) else shade(-3)
            for ring in REG[n]: cv2.fillPoly(ov, [np.int32(scr(Tx, M, ring) * 8)], col[::-1], cv2.LINE_AA, 3)
        img = cv2.addWeighted(img, 1 - .85 * kC, ov, .85 * kC, 0)
        for n in VAL:
            for ring in REG[n]: cv2.polylines(img, [np.int32(scr(Tx, M, ring) * 8)], True, (235, 240, 245), 2, cv2.LINE_AA, 3)
    # --- lifted regions ---
    def lift(n, col, k):
        if k <= 0: return
        sh = np.zeros((H // 4, W // 4), np.uint8); polys = []
        for ring in REG[n]:
            p = scr(Tx, M, ring); c = p.mean(0); p = c + (p - c) * (1 + .06 * k) + np.array([0, -16 * k]); polys.append(p)
            cv2.fillPoly(sh, [np.int32((p + [10, 26]) / 4 * 8)], 255, cv2.LINE_AA, 3)
        sh = cv2.GaussianBlur(sh, (0, 0), 5); sha = cv2.resize(sh, (W, H)).astype(np.float32)[..., None] / 255 * .6 * clip(k)
        nonlocal_img[0] = (nonlocal_img[0] * (1 - sha)).astype(np.uint8)
        layer = nonlocal_img[0].copy()
        for p in polys: cv2.fillPoly(layer, [np.int32(p * 8)], col[::-1], cv2.LINE_AA, 3)
        nonlocal_img[0] = cv2.addWeighted(nonlocal_img[0], 1 - .92 * clip(k), layer, .92 * clip(k), 0)
        for p in polys: cv2.polylines(nonlocal_img[0], [np.int32(p * 8)], True, (255, 255, 255), 4, cv2.LINE_AA, 3)
    nonlocal_img = [img]
    kCity = back((t - .2) / .6) * (1 - ease((t - S('butun') - .3) / .5)) + ease((t - S('siz')) / .5)
    kVil = back((t - S('tv')) / .6)
    if t > S('tv') - .1: lift('Tashkent', GREEN, kVil)
    lift('TashCity', RED, kCity if t < S('butun') + .9 or t > S('siz') else 0)
    img = nonlocal_img[0]
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def at(lon, lat): p = scr(Tx, M, np.array([[lon, lat]]))[0]; return p
    # ---------------- beats ----------------
    title(d, t, 0, S('xul') - .05, "NEGA TOSHKENTLIKLAR", "BOLA TUG'ISHNI KAMAYTIRDI?")
    if t < S('xul') - .05:
        a = int(255 * clip((t - .5) / .3) * clip((S('xul') - .05 - t) / .2)); x, y = at(69.27, 41.31)
        bignum(d, x, y - 190, "−6 500", a, (255, 236, 230), 104); tag(d, x, y - 120, "TOSHKENT SH.", a)
        if t > S('har') - .1:
            aa = int(255 * clip((t - S('har') + .1) / .25) * clip((S('xul') - .05 - t) / .2)); sc = 1 + .25 * (1 - back((t - S('har') + .1) / .4))
            bignum(d, W / 2, 1180, "HAR 7 TADAN 1 TA KAM", aa, GOLD, int(70 * sc))
    title(d, t, S('xul'), S('butun') - .05, "RASMIY STATISTIKA", "9 OY · O'TGAN YIL VA BU YIL")
    if S('xul') < t < S('butun') - .05:
        a = int(255 * clip((t - S('xul')) / .3) * clip((S('butun') - .05 - t) / .2)); x, y = at(69.27, 41.31)
        tag(d, x, y - 120, "TOSHKENT SH.", a)
        if t > S('qirq') - .1:
            aa = int(a * clip((t - S('qirq') + .1) / .25)); bignum(d, W / 2 + 170, 1020, "41 100", aa, CREAM, 84); tag(d, W / 2 + 170, 1075, "2026", aa, PM(28, 'ExtraBold'))
        if t > S('otgan') - .1:
            aa = int(a * clip((t - S('otgan') + .1) / .25)); bignum(d, W / 2 - 170, 1020, "47 700", aa, (200, 200, 200), 84); tag(d, W / 2 - 170, 1075, "2025", aa, PM(28, 'ExtraBold'), bg=(170, 170, 170))
        if t > S('olti') - .1:
            aa = int(a * clip((t - S('olti') + .1) / .25)); sc = 1 + .3 * (1 - back((t - S('olti') + .1) / .4))
            bignum(d, W / 2, 1200, "6 500 BOLA KAM!", aa, (255, 110, 100), int(80 * sc))
    title(d, t, S('butun'), S('eng') - .05, "BUTUN O'ZBEKISTON", "HAM KAMAYDI — LEKIN SEKINROQ")
    if S('butun') < t < S('eng') - .05 and t > S('har25') - .1:
        aa = int(255 * clip((t - S('har25') + .1) / .25) * clip((S('eng') - .05 - t) / .2)); sc = 1 + .25 * (1 - back((t - S('har25') + .1) / .4))
        bignum(d, W / 2, 1180, "HAR 25 TADAN 1 TA KAM", aa, GOLD, int(66 * sc))
    title(d, t, S('eng'), S('siz') - .05, "14 HUDUDDAN", "FAQAT 1 TASIDA KO'PAYDI")
    if S('tv') < t < S('siz') - .05:
        a = int(255 * clip((t - S('tv') - .9) / .3) * clip((S('siz') - .05 - t) / .2)); x, y = at(70.35, 40.95)
        if t > S('tort') - .1: bignum(d, x, y - 40, "+3 900", int(a * clip((t - S('tort') + .1) / .25)), (210, 255, 220), 100)
        tag(d, x, y + 30, "TOSHKENT VIL.", a); rank(d, "#1", a)
        x2, y2 = at(69.27, 41.31); tag(d, x2, y2 - 80, "SHAHAR", int(a * .9), PM(24, 'ExtraBold'))
    title(d, t, S('siz'), END0, "SHAHARDAN VILOYATGA", "KO'CHISHYAPTIMI?")
    if S('siz') < t < END0:
        a = int(255 * clip((t - S('siz')) / .3)); x, y = at(70.35, 40.95); tag(d, x, y, "TOSHKENT VIL. · +3 900", a)
        x2, y2 = at(69.27, 41.31); tag(d, x2, y2 - 90, "TOSHKENT SH. · −6 500", a)
        if t > S('izoh') - .1: ctext(d, 1180, "IZOHDA YOZING ↓", PM(56, 'Black'), GOLD, int(255 * clip((t - S('izoh') + .1) / .25)))
        if t > S('buni') - .1: tag(d, W / 2, 1270, "TOSHKENTLIK DO'STINGIZGA YUBORING", int(255 * clip((t - S('buni') + .1) / .25)), PM(30, 'ExtraBold'), bg=(210, 40, 50), fg=(255, 255, 255))
    subtitle(d, t)
    d.text((40, H - 54), SOURCE, font=PM(17, 'Medium'), fill=(255, 255, 255, 130))
    d.text((W - 150, H - 58), "@xu11as", font=PM(24, 'Bold'), fill=(255, 255, 255, 200))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .8 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi, 'RGBA'); a = int(255 * k)
        ctext(d, 760, "HIDDEN ORIGINS", PM(24, 'Bold'), (220, 220, 220), a, 0); ctext(d, 800, "@xu11as", PM(96, 'Black'), CREAM, a, 0)
        ctext(d, 940, "SIZNINGCHA, SABABI NIMA?", PM(40, 'ExtraBold'), GOLD, a, 0); ctext(d, 1000, "IZOHDA YOZING ↓", PM(32, 'Bold'), CREAM, a, 0)
        tag(d, W / 2, 1070, "+ OBUNA BO'LING", a, PM(28, 'ExtraBold'), bg=(210, 40, 50), fg=(255, 255, 255))
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
