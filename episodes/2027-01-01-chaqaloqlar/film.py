#!/usr/bin/env python3
"""Hidden Origins — Viloyatlar #3: yilning birinchi chaqaloqlari (2027-01-01 pm). Asos: ho_main / shifokorlar. O'ZGARTIRMANG, faqat SPEC.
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
K['xul'] = T('Xullas'); K['n902'] = T("to'qqiz", K['xul']); K['otg'] = T("O'tgan", K['n902']); K['n1094'] = T('bir', K['otg']); K['tort'] = T("To'rt", K['n1094'] + .8)
K['n1448'] = T('bir', K['tort']); K['eng'] = T('Eng', K['n1448']); K['n118'] = T('bir', K['eng']); K['far'] = T("Farg'onada", K['eng']); K['n138'] = T('bir', K['far'])
K['n109'] = T('bir', K['n138'] + .5); K['sur'] = T('Surxondaryoda', K['far']); K['n96'] = T("to'qson", K['sur']); K['sir'] = T('Sirdaryoda', K['sur']); K['n20'] = T('yigirmataga', K['sir'])
K['bu'] = T('Bu', K['sir']); K['n480'] = T("to'rt", K['bu']); K['qiz'] = T('qizlar', K['bu']); K['siz'] = T('Sizningcha', K['qiz']); K['izoh'] = T('Izohda', K['siz']); K['obuna'] = T('Obuna', K['izoh'])
S = K.__getitem__
VEND = WT[-1][1]; DUR = round(VEND + 2.6, 2); END0 = VEND + .25
SOURCE = "1-yanvar, soat 17:00 holatiga · Sog'liqni saqlash vazirligi (gazeta.uz, kun.uz 1.01.2027; anhor.uz 1.01.2026)"
VAL = {'Samarkand': 118, 'Ferghana': 109, 'Surkhandarya': 96, 'Namangan': 90, 'Andijon': 68, 'Sirdaryo': 20}
LBL = {'Samarkand': ("118", "SAMARQAND", 66.75, 39.95), 'Kashkadarya': ("", "QASHQADARYO", 65.95, 38.75), 'Karakalpakstan': ("", "QORAQALPOG'ISTON", 59.2, 43.4),
       'Bukhoro': ("", "BUXORO", 63.1, 40.2), 'Surkhandarya': ("96", "SURXONDARYO", 67.5, 37.95), 'Tashkent': ("", "TOSHKENT VIL.", 69.9, 41.0),
       'TashCity': ("", "TOSHKENT SH.", 69.27, 41.31), 'Namangan': ("90", "NAMANGAN", 71.2, 41.15), 'Andijon': ("68", "ANDIJON", 72.45, 40.6), 'Ferghana': ("109", "FARG'ONA", 71.4, 40.25),
       'Khorezm': ("", "XORAZM", 60.9, 41.3), 'Navoi': ("", "NAVOIY", 64.3, 42.0), 'Jizzakh': ("", "JIZZAX", 67.7, 40.3), 'Sirdaryo': ("20", "SIRDARYO", 68.75, 40.3)}
RT = {'Samarkand': 'eng', 'Ferghana': 'far', 'Surkhandarya': 'sur', 'Sirdaryo': 'sir'}
OV = {'Namangan': (71.0, 42.0), 'Andijon': (73.3, 40.0), 'Sirdaryo': (68.0, 41.3), 'Ferghana': (71.6, 39.5)}
V_UZ = (65.6, 40.9, 1480); V_H = (67.6, 40.0, 1150); V_SA = (66.6, 39.8, 700); V_FE = (71.6, 40.6, 560); V_SU = (67.4, 38.3, 700); V_SI = (68.7, 40.4, 520); V_E = (68.6, 40.2, 1000)
KEYS = [(0, *V_H), (S('eng') - .3, *V_H), (S('eng') + .8, *V_SA), (S('far') - .3, *V_SA), (S('far') + .9, *V_FE), (S('sur') - .3, *V_FE), (S('sur') + .9, *V_SU),
        (S('sir') - .3, *V_SU), (S('sir') + .8, *V_SI), (S('bu') - .2, *V_SI), (S('bu') + 1.0, *V_E), (S('siz') - .2, *V_E), (S('siz') + 1.0, 69.2, 40.3, 900), (DUR, 69.2, 40.3, 950)]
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
    vs = sorted(VAL.values()); i = vs.index(v) / (len(vs) - 1) if v in vs else 1.0; stops = WARM  # Kuyovlar palitrasi: past=sariq -> yuqori=to'q qizil
    x = i * (len(stops) - 1); j = min(int(x), len(stops) - 2); u = x - j
    return tuple(int(stops[j][c] + (stops[j + 1][c] - stops[j][c]) * u) for c in range(3))

# ---------- subtitles ----------
NUMS = [(["yetti","yildagi"],"7 yildagi"), (["soat","beshgacha"],"soat 17:00 gacha"), (["to'qqiz","yuz","ikki","ta"],"902 ta"), (["bir","ming","to'qson","to'rt","ta"],"1 094 ta"),
        (["to'rt","yil"],"4 yil"), (["bir","ming","to'rt","yuz","qirq","sakkiz","ta"],"1 448 ta"), (["bir","yuz","o'n","sakkiz","ta"],"118 ta"), (["bir","yuz","o'ttiz","sakkiz","ta"],"138 ta"),
        (["bir","yuz","to'qqiz","ta"],"109 ta"), (["bir","yuz","o'ttiz","beshtadan"],"135 tadan"), (["to'qson","oltitaga"],"96 taga"), (["o'n","to'qqiztadan"],"19 tadan"), (["yigirmataga"],"20 taga"),
        (["to'rt","yuz","sakson","ta"],"480 ta"), (["to'rt","yuz","yigirma","ikki","ta"],"422 ta"), (["birinchi","yanvar"],"1-yanvar")]
GOLDW = {"samarqandda", "farg'onada", "surxondaryoda", "sirdaryoda", "o'zbekistonda", "qozog'istonga"}
LAVW = {"chaqaloqlar", "chaqaloq", "kam", "kamaydi?", "o'g'il", "qizlar", "aksincha", "tushdi", "ruxsatnoma"}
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
def tcol(n): return S(RT[n]) - .1 if n in RT else S('siz')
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
    items = list(VAL.items())
    for n, v in items:
        k = ease((t - tcol(n)) / .5)
        if k <= 0: continue
        lay = ov.copy(); col = palette(v)
        for ring in REG[n]: cv2.fillPoly(lay, [np.int32(scr(Tx, M, ring) * 8)], col[::-1], cv2.LINE_AA, 3)
        ov = cv2.addWeighted(ov, 1 - k, lay, k, 0); any_ = True
    if any_: img = cv2.addWeighted(img, .38, ov, .62, 0)
    for n in VAL:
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
    def L(n, a, b, col=None): lift(n, col or palette(VAL[n]), back((t - a + .1) / .5) * (1 - ease((t - b + .1) / .4)))
    L('Samarkand', S('eng'), S('far')); L('Ferghana', S('far'), S('sur')); L('Surkhandarya', S('sur'), S('sir')); L('Sirdaryo', S('sir'), S('bu'))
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
        if n in OV:
            d.line([(x0, y0), (x, y)], fill=(255, 255, 255, int(a * .7)), width=2); d.ellipse([x0 - 5, y0 - 5, x0 + 5, y0 + 5], fill=(255, 255, 255, a))
        bignum(d, x, y, LBL[n][0], a, GOLDT if n == 'Samarkand' else WHITE, 64 if n == 'Samarkand' else 52)
    # ---------------- beats ----------------
    def side(n, x, y, t0, t1, col=WHITE, size=100):
        a = fade(t0, t1)
        if a <= 0: return
        px_, py_ = at(LBL[n][2], LBL[n][3]); d.line([(px_, py_), (x, y + 60)], fill=(255, 255, 255, int(a * .75)), width=3); d.ellipse([px_ - 7, py_ - 7, px_ + 7, py_ + 7], fill=(255, 255, 255, a))
        bignum(d, x, y, LBL[n][0], a, col, size); tag(d, x, y + 62, LBL[n][1], a, FB(30))
    def years(t0, t1):
        a = fade(t0, t1)
        if a <= 0: return
        x0, y0, x1, y1 = 70, 640, 1010, 1300
        d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(16, 16, 18, int(a * .86)))
        chip(d, (x0 + x1) / 2, y0 + 28, "1-YANVAR, 17:00 GACHA TUG'ILGANLAR", a, FB(30))
        data = [(2021, 1086, None), (2022, 1448, 'n1448'), (2023, 1312, None), (2024, 1043, None), (2025, 1040, None), (2026, 1094, 'n1094'), (2027, 902, 'n902')]
        for i, (yr, v, hk) in enumerate(data):
            cx = x0 + 70 + (x1 - x0 - 140) * i / 6; bw = 96; bh = 400; base = y1 - 80
            u = ease((t - t0 - .1 * i) / .6); h = bh * v / 1448 * u
            hot = hk is not None and t > S(hk) - .1
            col = (226, 58, 66) if yr == 2027 else (GOLDT if hot else (120, 120, 128))
            if h > 4: d.rounded_rectangle([cx - bw / 2, base - h, cx + bw / 2, base], 12, fill=col + (a,))
            if u > .05:
                s_ = f"{v:,}".replace(',', ' '); ctext(d, base - h - 50, s_, FB(36 if hot or yr == 2027 else 30), WHITE, int(a * clip(u * 2)), 4, cx)
            ctext(d, base + 14, str(yr), FB(30), GOLDT if yr == 2027 else CREAM, a, 3, cx)
        if t > S('tort') + 1.6: tag(d, W / 2, y1 + 24, "7 YILDAGI ENG KAM", fade(S('tort') + 1.6, t1), FB(46), (226, 58, 66), WHITE)
    def change(n, x, y, s_, t0, t1, note=None):
        a = fade(t0, t1)
        if a <= 0: return
        px_, py_ = at(LBL[n][2], LBL[n][3]); d.line([(px_, py_), (x, y + 60)], fill=(255, 255, 255, int(a * .75)), width=3); d.ellipse([px_ - 7, py_ - 7, px_ + 7, py_ + 7], fill=(255, 255, 255, a))
        bignum(d, x, y, s_, a, GOLDT, 110); tag(d, x, y + 66, LBL[n][1], a, FB(32))
        if note: tag(d, x, y + 130, note[0], a, FB(34), note[1], WHITE)
    e0 = S('xul') - .05
    title(d, t, 0, e0, "NEGA YANGI YIL CHAQALOQLARI", "7 YILDAGI ENG KAM?")
    big(880, "902", -.4, e0, 200, GOLDT); 
    if t < e0: chip(d, W / 2, 1010, "1-YANVAR 2027 · SOAT 17:00 GACHA", fade(.3, e0), FB(36))
    e1 = S('otg') - .05
    title(d, t, S('xul'), e1, "1-YANVAR, SOAT 17:00 GACHA", "O'ZBEKISTON BO'YICHA")
    big(900, "902", S('n902') - .1, e1, 220, GOLDT)
    if t > S('n902') + .5: chip(d, W / 2, 1040, "TA CHAQALOQ DUNYOGA KELDI", fade(S('n902') + .5, e1), FB(40))
    e2 = S('eng') - .05
    title(d, t, S('otg'), e2, "HAR YILI SHU KUNI", "QANCHA CHAQALOQ TUG'ILDI?")
    years(S('otg') - .1, e2)
    e3 = S('far') - .05
    title(d, t, S('eng'), e3, "ENG KO'PI: SAMARQAND", "1-YANVAR 2027")
    change('Samarkand', 760, 560, "118", S('n118') - .15, e3, ("1-O'RIN", (226, 58, 66)))
    e4 = S('sur') - .05
    title(d, t, S('far'), e4, "FARG'ONA", "O'TGAN YILI 1-O'RINDA EDI")
    change('Ferghana', 560, 560, "138 » 109", S('n138') - .1, e4, ("29 TA KAM", (226, 58, 66)) if t > S('n109') else None)
    e5 = S('sir') - .05
    title(d, t, S('sur'), e5, "SURXONDARYO", "ENG KO'P KAMAYGAN")
    change('Surkhandarya', 560, 560, "135 » 96", S('sur') + .4, e5, ("39 TA KAM", (226, 58, 66)) if t > S('n96') else None)
    e6 = S('bu') - .05
    title(d, t, S('sir'), e6, "SIRDARYO — AKSINCHA", "ENG KAM, LEKIN KO'PAYDI")
    change('Sirdaryo', 540, 560, "19 » 20", S('sir') + .4, e6, ("+1", (70, 150, 90)) if t > S('n20') else None)
    e7 = S('siz') - .05
    title(d, t, S('bu'), e7, "BU YIL O'G'IL BOLALAR KO'PROQ", "2026: 539 O'G'IL, 555 QIZ EDI")
    panel(d, t, S('bu') + .3, e7, "1-YANVAR 2027", [("O'G'IL", 480, "480", (92, 160, 230), S('n480') - .1), ("QIZ", 422, "422", SALMON, S('qiz'))], ("9 JUFT EGIZAK", S('qiz') + .9))
    e9 = S('obuna') - .05
    title(d, t, S('siz'), e9, "SIZNINGCHA, NEGA KAMAYDI?", "VILOYATINGIZDA NECHTA?")
    if t > S('siz') + .1:
        for n in VAL: ovnum(n, fade(S('siz') + .1, e9))
        chip(d, W / 2, 420, "8 HUDUD RAQAMI E'LON QILINMAGAN", fade(S('siz') + .6, e9), FB(28), CREAM)
    if S('izoh') - .1 < t < e9:
        ai = int(255 * clip((t - S('izoh') + .1) / .25)); ctext(d, 1350, "IZOHDA YOZING", FB(44), GOLD, ai, 4, W / 2 - 25)
        d.polygon([(W / 2 + 165, 1366), (W / 2 + 205, 1366), (W / 2 + 185, 1396)], fill=GOLD + (ai,))
    title(d, t, S('obuna'), END0, "OBUNA BO'LING — ERTAGA:", "")
    if t > S('obuna'): ctext(d, 340, "QOZOG'ISTONGA RUXSATNOMA KERAKMI?", FB(50), GOLDT, fade(S('obuna'), END0), 4)
    subtitle(d, t)
    cat(d, t, a=int(255 * (1 - clip((t - END0) / .3))))
    ctext(d, H - 46, SOURCE, FMd(17), (220, 220, 220), 150, 0)
    d.text((W - 170, H - 120), "@xu11as", font=FB(26), fill=(255, 255, 255, 220))
    out = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .55 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi, 'RGBA'); a = int(255 * k)
        d.rounded_rectangle([110, 720, 970, 1120], 28, fill=(14, 14, 16, int(a * .9)))
        chip(d, W / 2, 760, "VILOYATLAR #3 · HIDDEN ORIGINS", a, FB(28)); ctext(d, 830, "@xu11as", FB(100), WHITE, a, 0)
        ctext(d, 960, "ERTAGA: QOZOG'ISTONGA RUXSATNOMA KERAKMI?", FB(38), SALMON, a, 0); tag(d, W / 2, 1040, "+ OBUNA BO'LING", a, FB(28), bg=(226, 58, 66), fg=(255, 255, 255))
        cat(d, t, 540, 1330, a)
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out
if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
