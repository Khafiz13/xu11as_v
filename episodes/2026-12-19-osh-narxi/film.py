#!/usr/bin/env python3
"""Hidden Origins — @xu11as ASOSIY DIZAYN (Daromad / To'ylar videolari bilan bir xil). O'ZGARTIRMANG, faqat SPEC.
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
TEAL = (92, 204, 178); LIME = (176, 204, 96); YEL = (234, 204, 96); ORA = (236, 150, 64); RED = (224, 76, 76); SALMON = (244, 112, 104)

# ============================== SPEC ==============================
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
K = dict(xul=T('Xullas'), gur=T('bir', 7), gosht=T('yetti'), sab=T('bir', 9.5), tosh=T('Toshkent'), p134=T('yuz', 12), arz=T('Eng'), qq=T("Qoraqalpog'istonda"), p113=T('yuz', 16),
         xud=T('Xuddi'), f21=T('yigirma'), ikk=T('Ikkinchi'), far=T("Farg'ona"), p130=T('yuz', 22), sam=T('Samarqand'), tort=T("to'rtinchi"), lek=T('Lekin', 24), otg=T("O'tgan"), p115=T('yuz', 29),
         o11=T("O'n", 30.2), o18=T("o'n", 31), g2=T("Go'sht", 33), s2=T('sabzi', 33), p2=T('piyoz'), siz=T('Sizda'), izoh=T('Izohda'), buni=T('Buni'))
S = K.__getitem__
VEND = WT[-1][1]; DUR = round(VEND + 2.2, 2); END0 = VEND + .25
SOURCE = "1 kg guruchdan osh masalliqlari narxi · noyabr 2026 (dekabr 2025 bilan) · Milliy statistika qo'mitasi"
# value per region -> colour rank (low = teal ... high = red). Here: decline size (Toshkent vil. grew -> teal)
VAL = {'TashCity': 133782, 'Ferghana': 129926, 'Tashkent': 127122, 'Samarkand': 126311, 'Kashkadarya': 125231, 'Surkhandarya': 124413, 'Bukhoro': 123814,
       'Khorezm': 123073, 'Navoi': 122914, 'Jizzakh': 122230, 'Namangan': 121774, 'Andijon': 118240, 'Sirdaryo': 117472, 'Karakalpakstan': 112630}
V_CITY = (69.3, 41.22, 230); V_UZ = (64.9, 41.25, 1500); V_FS = (69.2, 40.2, 820)
KEYS = [(0, 69.3, 41.2, 300), (S('xul'), *V_CITY), (S('tosh') - .3, 69.2, 41.2, 260), (S('tosh') + 1.2, *V_UZ), (S('ikk') - .3, 65.1, 41.2, 1450), (S('ikk') + 1.0, *V_FS),
        (S('lek') - .2, 69.2, 40.25, 800), (S('lek') + 1.2, *V_CITY), (S('siz') - .2, 69.2, 41.2, 260), (S('siz') + 1.3, *V_UZ), (DUR, 64.9, 41.25, 1440)]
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
    vs = sorted(VAL.values()); i = vs.index(v) / (len(vs) - 1); stops = [TEAL, LIME, YEL, ORA, RED]
    x = i * (len(stops) - 1); j = min(int(x), len(stops) - 2); u = x - j
    return tuple(int(stops[j][c] + (stops[j + 1][c] - stops[j][c]) * u) for c in range(3))

# ---------- subtitles ----------
NUMS = [(["bir", "qozon"], "1 qozon"), (["bir", "kilo"], "1 kilo"), (["yetti", "yuz", "gramm"], "700 gramm"), (["yuz", "o'ttiz", "to'rt", "ming"], "134 ming"), (["yuz", "o'n", "uch", "ming."], "113 ming."),
        (["yigirma", "bir", "ming"], "21 ming"), (["yuz", "o'ttiz", "ming."], "130 ming."), (["yuz", "o'n", "besh", "ming"], "115 ming"), (["o'n", "bir", "oyda"], "11 oyda"), (["o'n", "sakkiz", "ming"], "18 ming")]
GOLDW = {'toshkentliklar', 'toshkentda', 'toshkent', "qoraqalpog'istonda:", "farg'ona:", 'samarqand'}
LAVW = {'qimmatga', 'arzoni', 'farq!', 'yomoni', 'qimmatladi!', 'qimmatlashdi.', 'qanchaga', 'tushyapti?'}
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
        f2 = FB(30); s2 = ' '.join(a2)  # letter-spaced
        if d.textlength(s2, font=f2) > W - 60: s2 = a2
        ctext(d, 255 + f1.size + 18, s2 if len(a2) < 22 else a2, f2, GOLD, a, 3)
def tag(d, x, y, s, a, f=None, bg=CREAM, fg=(28, 24, 20)):
    if a <= 0: return
    f = f or FB(30); tw = d.textlength(s, font=f)
    d.rounded_rectangle([x - tw / 2 - 16, y, x + tw / 2 + 16, y + f.size + 18], 5, fill=bg + (a,)); d.text((x - tw / 2, y + 5), s, font=f, fill=fg + (a,))
def chip(d, x, y, s, a, f=None, bg=CHIP): tag(d, x, y, s, a, f or FB(30), bg, (30, 24, 16))
def bignum(d, x, y, s, a, col=WHITE, size=96):
    if a <= 0: return
    f = FB(size); d.text((x - d.textlength(s, font=f) / 2, y - size / 2), s, font=f, fill=col + (a,), stroke_width=6, stroke_fill=(10, 8, 6, int(a * .8)))
def rank(d, s, a, col=TEAL): d.text((70, 1290), s, font=FB(130), fill=col + (a,), stroke_width=5, stroke_fill=(10, 8, 6, int(a * .7)))
def panel(d, t, t0, t1, title_s, bars, note=None):
    a = int(255 * clip((t - t0) / .3) * clip((t1 - t) / .3))
    if a <= 0: return
    x0, y0, x1, y1 = 120, 700, 960, 1300
    d.rounded_rectangle([x0, y0, x1, y1], 26, fill=(16, 16, 18, int(a * .86)))
    chip(d, (x0 + x1) / 2, y0 + 30, title_s, a)
    vmax = max(b[1] for b in bars) * 1.1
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
    if a <= 0: return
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
def frame(t):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        v = (1 - .6 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H * .47) / (H * .62)) ** 2, 0, 1))
        top = .35 + .65 * np.clip((yy - 40) / 420, 0, 1); bot = .45 + .55 * np.clip((H - 60 - yy) / 380, 0, 1)
        VIG = (v * top * bot).astype(np.float32)[..., None]
    Tx, key, M, s = view(t); lvl = 0 if s > .55 else 1 if s > .28 else 2; f = 2 ** lvl
    img = cv2.warpAffine(PYR[key][lvl], M @ np.diag([f, f, 1]).astype(np.float64), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    # choropleth
    kC = ease((t - S('tosh') - .3) / 1.2)
    if kC > 0:
        ov = img.copy()
        for n, v in VAL.items():
            if n == 'TashCity': continue
            for ring in REG[n]: cv2.fillPoly(ov, [np.int32(scr(Tx, M, ring) * 8)], palette(v)[::-1], cv2.LINE_AA, 3)
        img = cv2.addWeighted(img, 1 - .62 * kC, ov, .62 * kC, 0)
        for n in VAL:
            for ring in REG[n]: cv2.polylines(img, [np.int32(scr(Tx, M, ring) * 8)], True, (215, 222, 228), 1, cv2.LINE_AA, 3)
    else:  # thin borders
        for n in VAL:
            for ring in REG[n]: cv2.polylines(img, [np.int32(scr(Tx, M, ring) * 8)], True, (150, 158, 165), 1, cv2.LINE_AA, 3)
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
    if S('arz') < t < S('lek'): lift('Karakalpakstan', TEAL, back((t - S('qq') + .2) / .6) * (1 - ease((t - S('ikk')) / .4)))
    if S('ikk') < t < S('lek') + .6:
        kk = 1 - ease((t - S('lek')) / .5)
        lift('Samarkand', ORA, back((t - S('sam')) / .6) * kk); lift('Ferghana', palette(VAL['Ferghana']), back((t - S('far') + .2) / .6) * kk)
    lift('TashCity', RED, back((t - .2) / .6))
    im = Image.fromarray(cv2.cvtColor(buf[0], cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def at(lon, lat): return scr(Tx, M, np.array([[lon, lat]]))[0]
    # ---------------- beats ----------------
    title(d, t, 0, S('xul') - .05, "NEGA TOSHKENTLIKLAR", "OSHNI HAMMADAN QIMMATGA DAMLAYDI?")
    def lab(lon, lat, t0, t1, num, name, dy=0):
        a = int(255 * clip((t - t0) / .25) * clip((t1 - t) / .2))
        if a > 0: x, y = at(lon, lat); bignum(d, x, y + dy - 40, num, a, WHITE, 76); tag(d, x, y + dy + 12, name, a, FB(26))
    if t < S('xul') - .05:
        a = int(255 * clip((t - .4) / .3) * clip((S('xul') - .05 - t) / .2)); x, y = at(69.27, 41.31)
        tag(d, x, y - 110, "TOSHKENT SH.", a)
        chip(d, W / 2, 1010, "1 QOZON OSH · NOYABR 2026", a, FB(28))
        sc = 1 + .25 * (1 - back((t - .5) / .4)); bignum(d, W / 2, 1130, "134 MING SO'M", a, SALMON, int(104 * sc))
    title(d, t, S('xul'), S('tosh') - .05, "1 QOZON OSH", "STATISTIKA QO'MITASI HISOBI")
    if S('xul') < t < S('tosh') - .05:
        a = int(255 * clip((t - S('xul') - .1) / .3) * clip((S('tosh') - .05 - t) / .2))
        d.rounded_rectangle([120, 700, 960, 1300], 26, fill=(16, 16, 18, int(a * .86))); chip(d, W / 2, 730, "OSH MASALLIQLARI", a)
        for i, (nm, q, t0, col) in enumerate((("GURUCH", "1 KG", S('gur'), CREAM), ("GO'SHT", "700 G", S('gosht'), SALMON), ("SABZI", "1 KG", S('sab'), ORA))):
            u = clip((t - t0 + .1) / .25); aa = int(a * u); y = 830 + i * 122
            if aa <= 0: continue
            d.rounded_rectangle([160, y, 920, y + 102], 14, fill=(70, 70, 74, int(aa * .9))); d.rounded_rectangle([160, y, 178, y + 102], 6, fill=col + (aa,))
            d.text((210, y + 18), nm, font=FB(50), fill=WHITE + (aa,)); d.text((885 - d.textlength(q, font=FB(54)), y + 14), q, font=FB(54), fill=col + (aa,))
        ctext(d, 1222, "+ piyoz, yog', no'xat, zira, tuz", FB(30), (215, 215, 215), int(a * clip((t - S('sab')) / .3)), 0)
    title(d, t, S('tosh'), S('arz') - .05, "ENG QIMMAT OSH", "TOSHKENT SHAHRI · 1-O'RIN")
    title(d, t, S('arz'), S('xud') - .05, "ENG ARZON OSH", "QORAQALPOG'ISTON · 14-O'RIN")
    title(d, t, S('xud'), S('ikk') - .05, "XUDDI SHU OSH", "LEKIN NARXI BOSHQA")
    lab(69.0, 42.75, S('p134') - .1, S('ikk') - .1, "134 MING", "TOSHKENT SH.", -20)
    lab(60.1, 43.4, S('p113') - .1, S('ikk') - .1, "113 MING", "QORAQALPOG'ISTON")
    if S('f21') - .1 < t < S('ikk'):
        a = int(255 * clip((t - S('f21') + .1) / .2) * clip((S('ikk') - .05 - t) / .2)); chip(d, W / 2, 1230, "FARQ: 21 MING SO'M", a, FB(56), bg=(226, 58, 66))
    for t0, t1, r_ in ((S('p134'), S('arz'), "1"), (S('p113'), S('xud'), "14")):
        if t0 < t < t1: rank(d, r_, int(255 * clip((t - t0) / .2) * clip((t1 - .05 - t) / .2)), RED if r_ == "1" else TEAL)
    title(d, t, S('ikk'), S('lek') - .05, "ENG QIMMATLAR", "14 HUDUD ICHIDA")
    lab(71.25, 40.35, S('p130') - .1, S('lek') - .1, "130 MING", "2. FARG'ONA", 150)
    lab(66.9, 39.9, S('tort') - .1, S('lek') - .1, "126 MING", "4. SAMARQAND", 170)
    if S('ikk') + 1 < t < S('lek'):
        a = int(255 * clip((t - S('ikk') - 1) / .25) * clip((S('lek') - .1 - t) / .2)); x, y = at(69.27, 41.31); tag(d, x, y - 90, "1. TOSHKENT SH.", a, FB(26), bg=RED, fg=(255, 255, 255))
    title(d, t, S('lek'), S('g2') - .05, "ENG YOMONI BU EMAS", "TOSHKENT · 11 OYDA")
    panel(d, t, S('otg') - .1, S('g2') - .05, "1 QOZON OSH NARXI, SO'M", [("DEKABR 2025", 115491, "115 ming", (150, 150, 155), S('p115')), ("NOYABR 2026", 133782, "134 ming", RED, S('o11'))],
          ("18 MINGGA QIMMATLADI!", S('o18') - .1))
    title(d, t, S('g2'), S('siz') - .05, "MASALLIQ QIMMATLADI", "BIR YIL ICHIDA")
    if S('g2') < t < S('siz') - .05:
        a0 = 255 * clip((S('siz') - .05 - t) / .2)
        for i, (nm, t0, col) in enumerate((("GO'SHT", S('g2'), SALMON), ("SABZI", S('s2'), ORA), ("PIYOZ", S('p2'), CHIP))):
            u = clip((t - t0 + .05) / .2); y = 1000 + i * 125 + 30 * (1 - u); aa = int(a0 * u)
            if aa <= 0: continue
            d.rounded_rectangle([250, y, 830, y + 105], 14, fill=(16, 16, 18, int(aa * .88))); d.text((290, y + 16), nm, font=FB(56), fill=WHITE + (aa,))
            d.polygon([(730, y + 78), (790, y + 78), (760, y + 26)], fill=(226, 58, 66, aa))
    title(d, t, S('siz'), END0, "SAVOL", None)
    if S('siz') < t < END0:
        a = int(255 * clip((t - S('siz')) / .3))
        ctext(d, 1010, "SIZDA 1 QOZON OSH", FB(56), WHITE, a, 5); ctext(d, 1082, "QANCHAGA TUSHYAPTI?", FB(56), WHITE, a, 5)
        u1 = clip((t - S('siz') - .8) / .25); u2 = clip((t - S('siz') - 1.1) / .25)
        tag(d, W / 2 - 220, 1185, "100 MINGGACHA", int(a * u1), FB(34), bg=TEAL); tag(d, W / 2 + 220, 1185, "150 MINGDAN KO'P", int(a * u2), FB(34), bg=SALMON)
        if t > S('izoh') - .1: 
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
        ctext(d, 970, "SIZDA OSH QANCHAGA TUSHADI?", FB(40), SALMON, a, 0); tag(d, W / 2, 1040, "+ OBUNA BO'LING", a, FB(28), bg=(226, 58, 66), fg=(255, 255, 255))
        cat(d, t, 540, 1330, a)
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (270, 480)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3])
    for i in range(f0, min(f1, int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
