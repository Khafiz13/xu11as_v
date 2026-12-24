#!/usr/bin/env python3
"""Hidden Origins — Ichki ko'chish viloyatlar bo'yicha (2026-12-24). Asos: ho_main. @xu11as ASOSIY DIZAYN (Daromad / To'ylar videolari bilan bir xil). O'ZGARTIRMANG, faqat SPEC.
Elementlar: qorong'i vinyetkali relyefli sun'iy yo'ldosh; viloyatlar teal→sariq→to'q sariq→qizil; ko'tarilgan viloyat (oq chegara + soya)
+ katta raqam + krem yorliq; tilla chip; markaz sarlavha (oq) + tilla kichik qator; chapda rangli reyting raqami; qora panel ustunlar;
qora mushuk (pastda chapda); markaziy subtitr (raqam tilla, kalit so'z lavanda); kichik manba qatori; @xu11as.
Needs: out/wt.json, uz.png/.geo + uz_dem.npy, tash.png/.geo + tash_dem.npy (pipeline/fetch.py + pipeline/dem.py), ne/ (NE 10m admin-1)."""
import math, sys, json, os, cv2, numpy as np, shapefile
from shapely.geometry import shape
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; PMd = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
def FB(n): return ImageFont.truetype(PB, n)
def FMd(n): return ImageFont.truetype(PMd, n)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def back(u): u = min(1, max(0, u)); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def clip(u): return min(1, max(0, u))
WHITE = (255, 255, 255); CREAM = (250, 241, 226); GOLD = (246, 176, 82); CHIP = (246, 206, 92); LAV = (176, 184, 214)
WARM = [(255, 214, 90), (246, 168, 64), (232, 112, 56), (210, 72, 62), (176, 46, 72)]; GOLDT = (255, 224, 138)
CAT = True  # mushuk qoladi (muallif, 19-dek)
TEAL = (92, 204, 178); LIME = (176, 204, 96); YEL = (234, 204, 96); ORA = (236, 150, 64); RED = (224, 76, 76); SALMON = (244, 112, 104)

# ============================== SPEC ==============================
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"—').strip().lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]).split(' ')[0] == clean(word): return x[0]
    raise KeyError(word)
K = dict()
K['qh'] = T('Qashqadaryodan'); K['xul'] = T('Xullas'); K['qas'] = T('Qashqadaryoga'); K['ketg'] = T('ketgani', K['qas']); K['sam'] = T('Samarqand', K['ketg'])
K['qq'] = T("Qoraqalpog'iston", K['sam']); K['bux'] = T('Buxoro', K['qq']); K['sur'] = T('Surxondaryo', K['bux']); K['har'] = T('har', K['sur']); K['sir'] = T('Sirdaryo', K['har'])
K['farq'] = T('Farqi', K['sir']); K['qiz'] = T("qizig'i", K['farq']); K['faqat'] = T('Faqat', K['qiz']); K['tosh'] = T('Toshkent', K['faqat']); K['n91'] = T("to'qson", K['tosh'])
K['kun'] = T('kuni', K['n91']); K['ket2'] = T('Ketgani', K['kun']); K['n26'] = T('yigirma', K['ket2']); K['siz'] = T('Sizning', K['n26']); K['izoh'] = T('Izohda', K['siz'])
S = K.__getitem__
VEND = WT[-1][1]; DUR = round(VEND + 2.2, 2); END0 = VEND + .25
SOURCE = "Ko'chib kelganlar minus ketganlar, yanvar–sentabr 2026 · Milliy statistika qo'mitasi"
VAL = {'Kashkadarya': 5528, 'Karakalpakstan': 3212, 'Samarkand': 3180, 'Bukhoro': 3140, 'Surkhandarya': 2997, 'Tashkent': 2103, 'Namangan': 1891, 'Andijon': 1773,
       'Ferghana': 1643, 'Khorezm': 1563, 'Navoi': 1409, 'Jizzakh': 1311, 'Sirdaryo': 604}
NODATA = []
PLUS = 'TashCity'
LBL = {'Kashkadarya': ("-5 500", "QASHQADARYO", 65.95, 38.75), 'Karakalpakstan': ("-3 200", "QORAQALPOG'ISTON", 59.2, 43.4), 'Samarkand': ("-3 200", "SAMARQAND", 67.15, 40.05),
       'Bukhoro': ("-3 100", "BUXORO", 63.1, 40.2), 'Surkhandarya': ("-3 000", "SURXONDARYO", 67.5, 37.95), 'Tashkent': ("-2 100", "TOSHKENT VIL.", 70.25, 41.55),
       'Namangan': ("-1 900", "NAMANGAN", 71.2, 41.15), 'Andijon': ("-1 800", "ANDIJON", 72.45, 40.6), 'Ferghana': ("-1 600", "FARG'ONA", 71.4, 40.25),
       'Khorezm': ("-1 600", "XORAZM", 60.9, 41.3), 'Navoi': ("-1 400", "NAVOIY", 64.3, 42.0), 'Jizzakh': ("-1 300", "JIZZAX", 67.7, 40.3), 'Sirdaryo': ("-600", "SIRDARYO", 68.75, 40.3)}
RT = {'Kashkadarya': 'qas', 'Samarkand': 'sam', 'Karakalpakstan': 'qq', 'Bukhoro': 'bux', 'Surkhandarya': 'sur', 'Sirdaryo': 'sir'}
GRP = ['Samarkand', 'Karakalpakstan', 'Bukhoro', 'Surkhandarya']
OV = {'Tashkent': (70.7, 42.55), 'Namangan': (72.3, 41.95), 'Andijon': (73.35, 40.7), 'Ferghana': (72.5, 39.35), 'Sirdaryo': (69.3, 39.55), 'Jizzakh': (67.5, 41.05),
      'Samarkand': (66.3, 40.05), 'Bukhoro': (63.4, 39.75), 'Kashkadarya': (65.7, 38.55), 'Surkhandarya': (67.7, 37.6)}
V_UZ = (65.6, 40.9, 1480); V_TS = (69.27, 41.3, 120)
KEYS = [(0, 66.0, 39.2, 950), (S('xul') - .3, 66.0, 39.2, 900), (S('xul') + .9, *V_UZ), (S('faqat') - .2, *V_UZ), (S('tosh') + .9, *V_TS), (S('siz') - .25, *V_TS),
        (S('siz') + 1.0, *V_UZ), (DUR, 64.9, 40.9, 1500)]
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
def grade(img, dem, z):
    dem = cv2.GaussianBlur(dem, (0, 0), 1.2); mpp = 40075016 * math.cos(math.radians(41)) / (256 * 2 ** z)
    gy, gx = np.gradient(dem, mpp); slope = np.arctan(3.0 * np.hypot(gx, gy)); asp = np.arctan2(-gx, gy); az, alt = math.radians(315), math.radians(35)
    hs = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp), 0, 1)
    hs = cv2.resize(hs.astype(np.float32), (img.shape[1], img.shape[0]))
    f = img.astype(np.float32) * (.5 + .8 * hs[..., None])
    hsv = cv2.cvtColor(np.clip(f, 0, 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= .72
    o = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    return np.clip(o * np.array([.82, .92, 1.0]) * .74, 0, 255).astype(np.uint8)
class Tex:
    def __init__(self, name):
        z, X0, Y0 = map(int, open(D + name + '.geo').read().split()); img = cv2.imread(D + name + '.png')
        self.k = 256 * 2 ** z; self.x0, self.y0 = X0 / 2 ** z, Y0 / 2 ** z; self.h, self.w = img.shape[:2]; self.img = grade(img, np.load(D + name + '_dem.npy'), z)
    def px(self, lon, lat):
        x, y = merc(np.asarray(lon, float), np.asarray(lat, float)); return (x - self.x0) * self.k, (y - self.y0) * self.k
UZ = Tex('uz'); TS = Tex('tash'); PYR = {}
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
def palette(v):
    vs = sorted(VAL.values()); i = vs.index(v) / (len(vs) - 1); stops = WARM  # Kuyovlar palitrasi: past=sariq -> yuqori=to'q qizil
    x = i * (len(stops) - 1); j = min(int(x), len(stops) - 2); u = x - j
    return tuple(int(stops[j][c] + (stops[j + 1][c] - stops[j][c]) * u) for c in range(3))

# ---------- subtitles ----------
NUMS = [(['o\'n', 'sakkiz', 'yarim', 'ming'], '18 500'), (['besh', 'yarim', 'ming'], '5 500'), (['o\'n', 'uch', 'ming'], '13 ming'), (['to\'qson', 'bir', 'ming'], '91 ming'), (['uch', 'yuz', 'o\'ttizdan'], '330 dan'), (['oltmish', 'besh', 'ming'], '65 ming'), (['yigirma', 'olti', 'ming'], '26 ming'), (['to\'qqiz', 'baravar'], '9 baravar'), (['o\'n', 'uchtasida'], '13 tasida'), (['o\'n', 'to\'rt'], '14'), (['to\'qqiz', 'oyda'], '9 oyda'), (['uch', 'ming'], '3 000'), (['olti', 'yuz'], '600')]
OLDNUMS = [(["ming", "sakkiz", "yuz", "ellik", "dollar"], "1 850 dollar"), (["ming", "sakkiz", "yuz", "ellik"], "1 850"), (["to'rt", "yuz", "dollar"], "400 dollar"),
        (["yuz", "ellik", "to'rt", "ming"], "154 ming"), (["o'ttiz", "besh", "mingi"], "35 mingi"), (["ming", "besh", "yuzdan"], "1 500 dan"),
        (["uch", "ming", "besh", "yuz", "dollargacha"], "3 500 dollargacha"), (["to'rt", "yuz"], "400"), (["besh", "yuz"], "500"), (["olti", "yuz"], "600"),
        (["yetti", "yuzga"], "700 ga"), (["to'rt", "baravardan"], "4 baravardan"), (["o'n", "yilda"], "10 yilda"), (["ikki", "baravar"], "2 baravar"), (["to'rt", "baravar"], "4 baravar")]
GOLDW = {"qashqadaryodan", "qashqadaryoga", "toshkent", "shahri", "sirdaryo"}
LAVW = {'ketgan', 'ketgani', 'ketganlar', 'yutyapti', "qo'shildi", 'keldi', "ko'p"}
def build_subs():
    out = []; i = 0
    while i < len(WT):
        hit = None
        for seq, rep in NUMS:
            if [clean(x[2]) for x in WT[i:i + len(seq)]] == seq: hit = (seq, rep); break
        if hit:
            last = WT[i + len(hit[0]) - 1][2]; tail = ''.join(c for c in last[-2:] if c in '.,?!:')
            out.append([WT[i][0], WT[i + len(hit[0]) - 1][1], hit[1] + tail]); i += len(hit[0]); continue
        out.append(list(WT[i])); i += 1
    lines, cur = [], []
    for w in out:
        cur.append(w)
        if len(cur) >= 3 or sum(len(x[2]) for x in cur) > 20 or w[2][-1] in '.?!:,—': lines.append(cur); cur = []
    if cur: lines.append(cur)
    return lines
SUBS = build_subs(); SUBF = FB(50)
def subtitle(d, t):
    if t >= END0: return
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .25: line = L
    if not line: return
    sp = d.textlength('  ', font=SUBF); ws = [w[2] for w in line]
    tw = sum(d.textlength(w, font=SUBF) for w in ws) + sp * (len(ws) - 1); x = W / 2 - tw / 2; y = 1430
    for w, (t0, t1, _) in zip(ws, line):
        a = int(255 * clip((t - t0 + .08) / .12))
        if a > 0:
            lw = clean(w); col = GOLD if (any(ch.isdigit() for ch in w) or lw in GOLDW) else LAV if lw in LAVW else WHITE
            d.text((x, y), w, font=SUBF, fill=col + (a,), stroke_width=5, stroke_fill=(10, 8, 6, int(a * .85)))
        x += d.textlength(w, font=SUBF) + sp

def ctext(d, y, s, f, col, a, sw=4, x=W / 2):
    if a <= 0: return
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 8, 6, int(a * .75)))
def title(d, t, t0, t1, a1, a2):
    a = int(255 * clip((t - t0) / .25) * clip((t1 - t) / .25))
    if a <= 0: return
    f1 = FB(64)
    while d.textlength(a1, font=f1) > W - 50: f1 = FB(f1.size - 2)
    ctext(d, 255, a1, f1, WHITE, a, 4)
    if a2:
        if t0 == 0:  # hook: 2-qator ham katta tilla (Kuyovlar kabi)
            f2 = FB(50)
            while d.textlength(a2, font=f2) > W - 60: f2 = FB(f2.size - 2)
            ctext(d, 255 + f1.size + 14, a2, f2, GOLDT, a, 4); return
        f2 = FB(30); s2 = ' '.join(a2)  # letter-spaced
        if d.textlength(s2, font=f2) > W - 60: s2 = a2
        ctext(d, 255 + f1.size + 18, s2 if len(a2) < 22 else a2, f2, GOLD, a, 3)
def tag(d, x, y, s, a, f=None, bg=CREAM, fg=(28, 24, 20)):
    if a <= 0: return
    f = f or FB(30); tw = d.textlength(s, font=f)
    d.rounded_rectangle([x - tw / 2 - 16, y, x + tw / 2 + 16, y + f.size + 18], 5, fill=bg + (a,)); d.text((x - tw / 2, y + 5), s, font=f, fill=fg + (a,))
def chip(d, x, y, s, a, f=None, bg=CHIP): tag(d, x, y, s, a, f or FB(30), bg, (30, 24, 16))
def bignum(d, x, y, s, a, col=WHITE, size=96):
    f = FB(size); d.text((x - d.textlength(s, font=f) / 2, y - size / 2), s, font=f, fill=col + (a,), stroke_width=6, stroke_fill=(10, 8, 6, int(a * .8)))
def rank(d, s, a, col=GOLDT): d.text((70, 1290), s, font=FB(130), fill=col + (a,), stroke_width=5, stroke_fill=(10, 8, 6, int(a * .7)))
def panel(d, t, t0, t1, title_s, bars, note=None):
    a = int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    if a <= 0: return
    x0, y0, x1, y1 = 120, 700, 960, 1300
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(16, 16, 18, int(a * .86)))
    chip(d, (x0 + x1) / 2, y0 + 30, title_s, a)
    vmax = max(b[1] for b in bars)
    for i, (lab, v, txt, col, tb) in enumerate(bars):
        cx = x0 + (x1 - x0) * (i + 1) / (len(bars) + 1); bw = 120; bh = 380
        d.rounded_rectangle([cx - bw / 2, y1 - 80 - bh, cx + bw / 2, y1 - 80], 14, fill=(70, 70, 74, int(a * .9)))
        u = ease((t - tb) / .8); h = bh * v / vmax * u
        if h > 4: d.rounded_rectangle([cx - bw / 2, y1 - 80 - h, cx + bw / 2, y1 - 80], 14, fill=col + (a,))
        if u > .05: ctext(d, y1 - 80 - h - 70, txt, FB(56), WHITE, int(a * clip(u * 2)), 5, cx)
        tag(d, cx, y1 - 66, lab, a, FB(26))
    if note and t > note[1]: chip(d, (x0 + x1) / 2, y1 + 20, note[0], int(a * clip((t - note[1]) / .25)), FB(38), bg=(226, 58, 66))

# ---------- black cat mascot ----------
def cat(d, t, x0=150, y0=1700, a=255):
    if a <= 0 or not CAT: return
    bob = 3 * math.sin(t * 2.1); x, y = x0, y0 + bob; k = (10, 10, 12, a)
    d.ellipse([x - 52, y - 20, x + 40, y + 70], fill=k)                     # body
    d.ellipse([x - 34, y - 78, x + 30, y - 12], fill=k)                     # head
    d.polygon([(x - 32, y - 58), (x - 30, y - 98), (x - 8, y - 72)], fill=k)  # ears
    d.polygon([(x + 28, y - 58), (x + 26, y - 98), (x + 4, y - 72)], fill=k)
    ang = .6 * math.sin(t * 1.6); pts = []
    for i in range(14):
        u = i / 13; pts.append((x - 46 - 50 * u * math.cos(ang * u), y + 60 - 70 * u + 20 * math.sin(ang + u * 3)))
    d.line(pts, fill=k, width=13, joint='curve')
    blink = (t % 3.7) < .12
    for ex in (-16, 12):
        if blink: d.line([(x + ex - 9, y - 46), (x + ex + 9, y - 46)], fill=(240, 240, 240, a), width=3)
        else:
            d.ellipse([x + ex - 11, y - 57, x + ex + 11, y - 35], fill=(245, 245, 240, a)); d.ellipse([x + ex - 5, y - 52, x + ex + 5, y - 40], fill=(10, 10, 12, a))

VIG = None
PLUSCOL = (92, 204, 178)
def tcol(n): return S(RT[n]) - .1 if n in RT else S('qiz') + .2
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        v = (1 - .6 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .47) / (H * .62)) ** 2, 0, 1))
        top = .35 + .65 * np.clip((yy - 40) / 420, 0, 1); bot = .45 + .55 * np.clip((H - 60 - yy) / 380, 0, 1)
        VIG = (v * top * bot).astype(np.float32)[..., None]
    Tx, key, M, s = view(t); lvl = 0 if s > .55 else 1 if s > .28 else 2; f = 2 ** lvl
    img = cv2.warpAffine(PYR[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    ov = img.copy(); any_ = False
    items = list(VAL.items()) + [(PLUS, None)]
    for n, v in items:
        if n == 'Kashkadarya' and t < S('xul') + .3: k = 1
        elif n == PLUS: k = ease((t - S('tosh') + .1) / .5)
        else: k = ease((t - tcol(n)) / .5)
        if k <= 0: continue
        lay = ov.copy(); col = PLUSCOL if n == PLUS else palette(v)
        for ring in REG[n]: cv2.fillPoly(lay, [np.int32(scr(Tx, M, ring) * 8)], col[::-1], cv2.LINE_AA, 3)
        ov = cv2.addWeighted(ov, 1 - k, lay, k, 0); any_ = True
    if any_: img = cv2.addWeighted(img, .38, ov, .62, 0)
    for n in list(VAL) + [PLUS]:
        for ring in REG[n]: cv2.polylines(img, [np.int32(scr(Tx, M, ring) * 8)], True, (200, 206, 212), 1, cv2.LINE_AA, 3)
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    buf = [img]
    def lift(n, col, k):
        if k <= 0: return
        sh = np.zeros((H // 4, W // 4), np.uint8); polys = []
        for ring in REG[n]:
            p = scr(Tx, M, ring); c = p.mean(0); p = c + (p - c) * (1 + .05 * k) + np.array([0, -14 * k]); polys.append(p)
            cv2.fillPoly(sh, [np.int32((p + [8, 22]) / 4 * 8)], 255, cv2.LINE_AA, 3)
        sha = cv2.resize(cv2.GaussianBlur(sh, (0, 0), 5), (W, H)).astype(np.float32)[..., None] / 255 * .65 * clip(k)
        im_ = (buf[0] * (1 - sha)).astype(np.uint8); layer = im_.copy()
        for p in polys: cv2.fillPoly(layer, [np.int32(p * 8)], col[::-1], cv2.LINE_AA, 3)
        im_ = cv2.addWeighted(im_, 1 - .95 * clip(k), layer, .95 * clip(k), 0)
        for p in polys: cv2.polylines(im_, [np.int32(p * 8)], True, (255, 255, 255), 3, cv2.LINE_AA, 3)
        buf[0] = im_
    # lifts
    lift('Kashkadarya', palette(VAL['Kashkadarya']), back((t + .3) / .5) * (1 - ease((t - S('sam') + .1) / .4)))
    for n in GRP: lift(n, palette(VAL[n]), back((t - S(RT[n]) + .1) / .5) * (1 - ease((t - S('sir') + .1) / .4)))
    lift('Sirdaryo', palette(VAL['Sirdaryo']), back((t - S('sir') + .1) / .5) * (1 - ease((t - S('qiz') + .1) / .4)))
    lift(PLUS, PLUSCOL, back((t - S('tosh') + .1) / .5) * (1 - ease((t - S('siz') + .1) / .4)))
    im = Image.fromarray(cv2.cvtColor(buf[0], cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def at(lon, lat): return scr(Tx, M, np.array([[lon, lat]]))[0]
    def fade(t0, t1): return int(255 * clip((t - t0) / .22) * clip((t1 - t) / .2))
    def lab(n, t0, t1, big=76, dy=0, col=WHITE, name=True):
        a = fade(t0, t1)
        if a <= 0: return
        num, nm, lon, lat = LBL[n]; x, y = at(lon, lat); sc = 1 + .3 * (1 - back((t - t0) / .4))
        bignum(d, x, y + dy - big * .55, num, a, col, int(big * sc))
        if name: tag(d, x, y + dy + 12, nm, a, FB(26 if big < 90 else 32))
    def big(y, s_, t0, t1, size=120, col=GOLDT, x=W / 2):
        a = fade(t0, t1)
        if a > 0: bignum(d, x, y, s_, a, col, int(size * (1 + .25 * (1 - back((t - t0) / .4)))))
    def ovnum(n, a):
        if a <= 0: return
        x0, y0 = at(LBL[n][2], LBL[n][3]); lon, lat = OV.get(n, LBL[n][2:]); x, y = at(lon, lat)
        if n in OV and n not in ('Samarkand', 'Bukhoro', 'Kashkadarya', 'Surkhandarya'):
            d.line([(x0, y0), (x, y)], fill=(255, 255, 255, int(a * .7)), width=2); d.ellipse([x0 - 5, y0 - 5, x0 + 5, y0 + 5], fill=(255, 255, 255, a))
        bignum(d, x, y, LBL[n][0], a, GOLDT if n == 'Kashkadarya' else WHITE, 54 if n == 'Kashkadarya' else 40)
    # ---------------- beats ----------------
    e0 = S('xul') - .05
    title(d, t, 0, e0, "NEGA QASHQADARYODAN KETAYOTGANLAR", "KELAYOTGANLARDAN 5 500 KO'P?")
    lab('Kashkadarya', -.4, e0, 120, 230, GOLDT)
    e1 = S('qas') - .05
    title(d, t, S('xul'), e1, "9 OYDA KIM QAYERGA KO'CHDI?", "KELGANLAR MINUS KETGANLAR")
    if t > S('xul') + .5: chip(d, W / 2, 1150, "HUDUDLAR BO'YICHA · YANVAR–SENTABR 2026", fade(S('xul') + .5, e1), FB(34))
    e2 = S('sam') - .05
    title(d, t, S('qas'), e2, "QASHQADARYO", "ENG KO'P ODAM KETGAN JOY")
    if S('qas') < t < e2:
        chip(d, W / 2, 640, "KO'CHIB KELDI", fade(S('qas'), e2), FB(34), CREAM); big(770, "13 000", S('qas') + .4, e2, 120, TEAL)
        if t > S('ketg') - .1:
            chip(d, W / 2, 880, "KETDI", fade(S('ketg') - .1, e2), FB(34), CREAM); big(1010, "18 500", S('ketg') - .1, e2, 120, SALMON)
    e3 = S('sir') - .05
    title(d, t, S('sam'), e3, "HAR BIRIDAN", "3 000 ATROFIDA KO'P KETGAN")
    for n in GRP: lab(n, S(RT[n]) - .05, e3, 70)
    e4 = S('qiz') - .05
    title(d, t, S('sir'), e4, "ENG KAMI · SIRDARYO", "ATIGI 600")
    lab('Sirdaryo', S('sir') + .1, e4, 96, 0, GOLDT)
    if t > S('farq') + .3:
        lab('Kashkadarya', S('farq') + .3, e4, 70, 0, WHITE)
        tag(d, W / 2, 1160, "9 BARAVAR FARQ!", fade(S('farq') + .3, e4), FB(56), (226, 58, 66), WHITE)
    e5 = S('faqat') - .05
    title(d, t, S('qiz'), e5, "14 HUDUDDAN 13 TASIDA", "KETGANLAR KO'P")
    if t > S('qiz') + .3:
        for n in LBL:
            a = fade(S('qiz') + .3, e5)
            ovnum(n, a)
    e6 = S('ket2') - .05
    title(d, t, S('faqat'), e6, "FAQAT BITTA JOY YUTYAPTI", "TOSHKENT SHAHRI")
    if S('n91') - .1 < t < e6:
        big(720, "91 000", S('n91') - .1, e6, 140, TEAL); chip(d, W / 2, 800, "9 OYDA KO'CHIB KELDI", fade(S('n91') - .1, e6), FB(36), CREAM)
        if t > S('kun') - .2: tag(d, W / 2, 1180, "HAR KUNI 330 DAN ORTIQ ODAM", fade(S('kun') - .2, e6), FB(46), (226, 58, 66), WHITE)
    e7 = S('siz') - .05
    title(d, t, S('ket2'), e7, "TOSHKENT SHAHRI", "KELDI 91 000 · KETDI 65 000")
    if S('ket2') < t < e7:
        chip(d, W / 2, 640, "KETDI", fade(S('ket2'), e7), FB(34), CREAM); big(770, "65 000", S('ket2') + .3, e7, 120, SALMON)
        if t > S('n26') - .1:
            chip(d, W / 2, 900, "SHAHARGA QO'SHILDI", fade(S('n26') - .1, e7), FB(34), CREAM); big(1040, "+26 000", S('n26') - .1, e7, 140, TEAL)
    title(d, t, S('siz'), END0, "SIZNING VILOYATINGIZDAN", "HAM KETISHYAPTIMI?")
    if t > S('siz') + .9:
        for n in LBL:
            ovnum(n, fade(S('siz') + .9, END0))
        a = fade(S('siz') + .9, END0); x0, y0 = at(69.27, 41.31); x, y = at(66.9, 43.1)
        if a > 0: d.line([(x0, y0), (x, y + 20)], fill=TEAL + (int(a * .8),), width=3); bignum(d, x, y, "+26 000", a, TEAL, 56)
    if S('izoh') - .1 < t < END0:
        ai = int(255 * clip((t - S('izoh') + .1) / .25)); ctext(d, 1290, "IZOHDA YOZING", FB(44), GOLD, ai, 4, W / 2 - 25)
        d.polygon([(W / 2 + 165, 1306), (W / 2 + 205, 1306), (W / 2 + 185, 1336)], fill=GOLD + (ai,))
    subtitle(d, t)
    cat(d, t, a=int(255 * (1 - clip((t - END0) / .3))))
    ctext(d, H - 46, SOURCE, FMd(17), (220, 220, 220), 150, 0)
    d.text((W - 170, H - 120), "@xu11as", font=FB(26), fill=(255, 255, 255, 220))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .55 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi, 'RGBA'); a = int(255 * k)
        d.rounded_rectangle([110, 720, 970, 1120], 28, fill=(14, 14, 16, int(a * .9)))
        chip(d, W / 2, 760, "HIDDEN ORIGINS", a, FB(28)); ctext(d, 830, "@xu11as", FB(100), WHITE, a, 0)
        ctext(d, 970, "SIZ QAYERDANSIZ?", FB(40), SALMON, a, 0); tag(d, W / 2, 1040, "+ OBUNA BO'LING", a, FB(28), bg=(226, 58, 66), fg=(255, 255, 255))
        cat(d, t, 540, 1330, a)
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out
if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
