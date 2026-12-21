#!/usr/bin/env python3
"""Hidden Origins — Uy uchun necha yil (2026-12-21). Asos: ho_main. @xu11as ASOSIY DIZAYN (Daromad / To'ylar videolari bilan bir xil). O'ZGARTIRMANG, faqat SPEC.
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
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
K = dict(navh=T('Navoiyda'), xul=T('Xullas'), narx=T('Narxini'), oyl=T('oylikka'), sharti=T('Bitta'), sarf=T('oylikdan'), ovq=T('ovqatga'), kiy=T('kiyimga'), toy=T("to'yga"),
         nav=T('Navoiyda', 17), nuk=T('Nukusda'), urg=T('Urganchda'), uch3=T('Qarshi'), qar=T('Qarshi'), qoq=T("Qo'qon"), chi=T('Chirchiqda'),
         ikki2=T('Buxoro'), bux=T('Buxoro'), ter=T('Termizda'), sam=T('Samarqandda', 26), n14=T("o'n", 27), metr=T('bir', 29.2), oy2=T('oylik', 32), bitta=T('Bitta', 33), yarim=T('yarim', 34),
         tosh=T('Toshkentda-chi'), yan=T('Yangihayotda'), shay=T('Shayxontohurda'), n15=T("o'n", 40), siz=T('Sizda'), izoh=T('Izohda'))
S = K.__getitem__
VEND = WT[-1][1]; DUR = round(VEND + 2.2, 2); END0 = VEND + .25
SOURCE = "50 m² × kvartira narxi (e'lonlar, 1-sentabr 2026) ÷ mediana oylik (yanvar–avgust 2026) · Milliy statistika, Kadastr"
VAL = {'Navoi': 5.03, 'Karakalpakstan': 6.69, 'Khorezm': 8.52, 'Tashkent': 8.69, 'Kashkadarya': 8.81, 'Ferghana': 8.86, 'Bukhoro': 9.84, 'Surkhandarya': 10.09, 'Samarkand': 14.05, 'TashCity': 15.52}
NODATA = ['Andijon', 'Namangan', 'Jizzakh', 'Sirdaryo']
LBL = {'Navoi': ("5", "NAVOIY", 64.0, 41.9), 'Karakalpakstan': ("7", "NUKUS", 59.6, 43.2), 'Khorezm': ("8,5", "URGANCH", 60.75, 41.3), 'Kashkadarya': ("9", "QARSHI", 65.9, 38.75),
       'Ferghana': ("9", "QO'QON", 71.7, 39.9), 'Tashkent': ("9", "CHIRCHIQ", 70.0, 41.6), 'Bukhoro': ("10", "BUXORO", 63.0, 40.35), 'Surkhandarya': ("10", "TERMIZ", 67.6, 37.75),
       'Samarkand': ("14", "SAMARQAND", 66.5, 39.65)}
GR = [('nav', 'nuk', ['Navoi']), ('nuk', 'urg', ['Karakalpakstan']), ('urg', 'uch3', ['Khorezm']), ('uch3', 'ikki2', ['Kashkadarya', 'Ferghana', 'Tashkent']),
      ('ikki2', 'sam', ['Bukhoro', 'Surkhandarya']), ('sam', 'tosh', ['Samarkand'])]
RT = {'Navoi': 'nav', 'Karakalpakstan': 'nuk', 'Khorezm': 'urg', 'Kashkadarya': 'qar', 'Ferghana': 'qoq', 'Tashkent': 'chi', 'Bukhoro': 'bux', 'Surkhandarya': 'ter', 'Samarkand': 'sam', 'TashCity': 'tosh'}
V_HOOK = (65.4, 40.9, 760); V_UZ = (65.0, 41.0, 1480); V_SAM = (66.5, 39.9, 520); V_CITY = (69.27, 41.31, 150)
KEYS = [(0, *V_HOOK), (S('xul') - .1, 65.4, 40.9, 730), (S('xul') + 1.2, *V_UZ), (S('sam') - .2, 65.0, 41.0, 1440), (S('sam') + 1.0, *V_SAM), (S('tosh') - .1, 66.5, 39.9, 490),
        (S('tosh') + 1.0, *V_CITY), (S('siz') - .1, 69.27, 41.31, 142), (S('siz') + 1.2, *V_UZ), (DUR, 65.0, 41.0, 1460)]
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
NUMS = [(["o'n", "to'rt", "yil,"], "14 yil,"), (["o'n", "to'rt", "yil!"], "14 yil!"), (["besh", "yil"], "5 yil"), (["besh", "yil."], "5 yil."), (["ellik", "metrlik"], "50 metrlik"),
        (["yetti", "yilga"], "7 yilga"), (["sakkiz", "yarim", "yil."], "8,5 yil."), (["to'qqiz", "yilga"], "9 yilga"), (["o'n", "yil."], "10 yil."),
        (["o'n", "bir", "million", "sakkiz", "yuz", "ming", "so'm,"], "11,8 mln so'm,"), (["uch", "yarim", "million."], "3,5 mln."), (["o'n", "besh", "yarim", "yil!"], "15,5 yil!")]
GOLDW = {'samarqandda', 'navoiyda', 'toshkentda-chi?', 'shayxontohurda'}
LAVW = {'sarflamaysiz!', 'ovqatga,', 'kiyimga,', "to'yga.", 'kelmaydi!', 'yarim'}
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
            lw = w.lower(); col = GOLD if (any(ch.isdigit() for ch in w) or lw in GOLDW) else LAV if lw in LAVW else WHITE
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
def tcol(n):  # when region gets coloured (counted)
    return S(RT[n]) - .1
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        v = (1 - .6 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .47) / (H * .62)) ** 2, 0, 1))
        top = .35 + .65 * np.clip((yy - 40) / 420, 0, 1); bot = .45 + .55 * np.clip((H - 60 - yy) / 380, 0, 1)
        VIG = (v * top * bot).astype(np.float32)[..., None]
    Tx, key, M, s = view(t); lvl = 0 if s > .55 else 1 if s > .28 else 2; f = 2 ** lvl
    img = cv2.warpAffine(PYR[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # cumulative choropleth: each region fills when counted; hook regions filled from frame 0
    ov = img.copy(); any_ = False
    for n, v in VAL.items():
        k = 1 if (t < S('xul') and n in ('Samarkand', 'Navoi')) else 1 - ease((t - S('xul')) / .5) if (t < S('nav') - .3 and n in ('Samarkand', 'Navoi')) else ease((t - tcol(n)) / .5) if t >= S('nav') - .2 else 0
        if k <= 0: continue
        lay = ov.copy()
        for ring in REG[n]: cv2.fillPoly(lay, [np.int32(scr(Tx, M, ring) * 8)], palette(v)[::-1], cv2.LINE_AA, 3)
        ov = cv2.addWeighted(ov, 1 - k, lay, k, 0); any_ = True
    if any_: img = cv2.addWeighted(img, .38, ov, .62, 0)
    for n in list(VAL) + NODATA:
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
    # hook lifts
    kh = 1 - ease((t - S('xul') + .2) / .5)
    lift('Navoi', palette(VAL['Navoi']), back((t - S('navh') + .1) / .5) * kh)
    lift('Samarkand', palette(VAL['Samarkand']), back((t + .3) / .5) * kh)
    for g0, g1, regs in GR:
        if S(g0) - .2 < t < S(g1) + .4:
            kk = 1 - ease((t - S(g1) + .05) / .4)
            for n in regs: lift(n, palette(VAL[n]), back((t - S(RT[n]) + .1) / .5) * kk)
    lift('TashCity', palette(VAL['TashCity']), max(0, back((t - S('tosh') - .2) / .5) * (1 - ease((t - S('siz') + .1) / .4))))
    im = Image.fromarray(cv2.cvtColor(buf[0], cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def at(lon, lat): return scr(Tx, M, np.array([[lon, lat]]))[0]
    def fade(t0, t1): return int(255 * clip((t - t0) / .22) * clip((t1 - t) / .2))
    def lab(n, t0, t1, big=76, dy=0, col=WHITE):
        a = fade(t0, t1)
        if a <= 0: return
        num, name, lon, lat = LBL[n]; x, y = at(lon, lat); sc = 1 + .3 * (1 - back((t - t0) / .4))
        bignum(d, x, y + dy - big * .55, num + " YIL", a, col, int(big * sc)); tag(d, x, y + dy + 12, name, a, FB(26 if big < 90 else 32))
    def big(y, s_, t0, t1, size=120, col=GOLDT, x=W / 2):
        a = fade(t0, t1)
        if a > 0: bignum(d, x, y, s_, a, col, int(size * (1 + .25 * (1 - back((t - t0) / .4)))))
    # ---------------- beats ----------------
    e0 = S('xul') - .05
    title(d, t, 0, e0, "NEGA SAMARQANDDA UY UCHUN", "14 YIL ISHLASH KERAK?")
    lab('Samarkand', -.4, e0, 120, 60, GOLDT); lab('Navoi', S('navh') - .1, e0, 110, -40)
    title(d, t, S('xul'), S('sharti') - .05, "QANDAY HISOBLADIK?", "UY NARXI ÷ OYLIK")
    e1 = S('sharti') - .05
    big(880, "50 m²", S('xul') + .7, e1, 170)
    if t > S('xul') + .7: chip(d, W / 2, 985, "ODDIY KVARTIRA", fade(S('xul') + .7, e1), FB(34), CREAM)
    big(1110, "÷", S('narx'), e1, 110, WHITE)
    if t > S('oyl') - .7: chip(d, W / 2, 1200, "O'SHA VILOYATDAGI O'RTADAGI OYLIK", fade(S('oyl') - .7, e1), FB(38)); ctext(d, 1270, "ishlaydiganlarning yarmi shundan kam oladi", FMd(30), WHITE, fade(S('oyl') - .5, e1), 4)
    e2 = S('nav') - .05
    title(d, t, S('sharti'), e2, "BITTA SHARTI BOR", "1 SO'M HAM SARFLAMAYSIZ")
    for i, (k, w) in enumerate((('ovq', "OVQAT"), ('kiy', "KIYIM"), ('toy', "TO'Y"))):
        t0 = S(k) - .1; a = fade(t0, e2)
        if a > 0:
            y = 820 + i * 165; bignum(d, W / 2, y, w, a, WHITE, int(118 * (1 + .25 * (1 - back((t - t0) / .4))))); u = ease((t - t0 - .3) / .25); hw = d.textlength(w, font=FB(118)) / 2 + 30
            if u > 0: d.line([(W / 2 - hw, y + 28), (W / 2 - hw + 2 * hw * u, y + 28 - 30 * u)], fill=(226, 58, 66, a), width=14)
    if S('sarf') < t < S('ovq') - .1: big(1000, "0 SO'M", S('sarf') + .4, S('ovq') - .1, 170)
    titles = {'nav': ("ENG TEZ: NAVOIY", "OYLIK 6,2 MLN · UY 7,5 MLN/m²"), 'nuk': ("NUKUS", "7 YILGA YAQIN"), 'urg': ("URGANCH", "8 YARIM YIL"), 'uch3': ("QARSHI, QO'QON, CHIRCHIQ", "9 YILGA YAQIN"),
              'ikki2': ("BUXORO VA TERMIZ", "10 YIL"), 'sam': ("SAMARQAND", "TOSHKENTDAN KEYIN ENG UZOQ")}
    for g0, g1, regs in GR:
        title(d, t, S(g0), S(g1) - .05, *titles[g0])
        for n in regs:
            if n == 'Samarkand': lab(n, S('n14') - .1, S('metr') - .1, 150, 60, GOLDT)
            else: lab(n, S(RT[n]) - .05, S(g1) - .05, 84 if len(regs) == 1 else 62)
    # keep earlier results on the map as small numbers
    for g0, g1, regs in GR[:-1]:
        for n in regs:
            a = int(fade(S(g1) + .1, S('sam') - .1) * .9)
            if a > 0: x, y = at(LBL[n][2], LBL[n][3]); bignum(d, x, y - 10, LBL[n][0], a, WHITE, 46)
    e3 = S('tosh') - .05
    if S('metr') - .1 < t < e3:
        a = fade(S('metr') - .1, e3); chip(d, W / 2, 640, "1 m² UY", a, FB(38), CREAM); big(770, "11,8 MLN", S('metr') + .3, e3, 130)
        if t > S('oy2') - .1: chip(d, W / 2, 1040, "1 OYLIK", fade(S('oy2') - .1, e3), FB(38), CREAM); big(1170, "3,5 MLN", S('oy2') + .1, e3, 130, WHITE)
        if t > S('yarim') - .1: tag(d, W / 2, 1300, "YARIM METR HAM KELMAYDI", fade(S('yarim') - .1, e3), FB(48), (226, 58, 66), WHITE)
    e4 = S('siz') - .05
    title(d, t, S('tosh'), e4, "TOSHKENTDA-CHI?", "TUMANIGA QARAB")
    big(1180, "7 YIL", S('yan') + .3, e4, 120, WHITE); 
    if t > S('yan') - .1: tag(d, W / 2, 1250, "YANGIHAYOT", fade(S('yan') - .1, e4), FB(34))
    big(740, "15,5 YIL", S('n15') - .1, e4, 170)
    if t > S('shay') - .1: tag(d, W / 2, 845, "SHAYXONTOHUR", fade(S('shay') - .1, e4), FB(36))
    title(d, t, S('siz'), END0, "SIZGA UY OLISHGA", "NECHA YIL KERAK?")
    if t > S('siz') + .4:
        for n in LBL:
            a = fade(S('siz') + .4, END0); x, y = at(LBL[n][2], LBL[n][3]); bignum(d, x, y - 10, LBL[n][0], a, GOLDT if n == 'Samarkand' else WHITE, 56)
    if S('izoh') - .1 < t < END0:
        ai = int(255 * clip((t - S('izoh') + .1) / .25)); ctext(d, 1290, "IZOHDA YOZING", FB(44), GOLD, ai, 4, W / 2 - 25)
        d.polygon([(W / 2 + 165, 1306), (W / 2 + 205, 1306), (W / 2 + 185, 1336)], fill=GOLD + (ai,))
    subtitle(d, t)
    cat(d, t, a=int(255 * (1 - clip((t - END0) / .3))))
    ctext(d, H - 46, SOURCE, FMd(17), (220, 220, 220), 150, 0)
    d.text((W - 170, H - 120), "@xu11as", font=FB(26), fill=(255, 255, 255, 220))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:  # end card
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .55 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi, 'RGBA'); a = int(255 * k)
        d.rounded_rectangle([110, 720, 970, 1120], 28, fill=(14, 14, 16, int(a * .9)))
        chip(d, W / 2, 760, "HIDDEN ORIGINS", a, FB(28)); ctext(d, 830, "@xu11as", FB(100), WHITE, a, 0)
        ctext(d, 970, "SIZGA NECHA YIL KERAK?", FB(40), SALMON, a, 0); tag(d, W / 2, 1040, "+ OBUNA BO'LING", a, FB(28), bg=(226, 58, 66), fg=(255, 255, 255))
        cat(d, t, 540, 1330, a)
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out
if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
