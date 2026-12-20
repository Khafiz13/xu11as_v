#!/usr/bin/env python3
"""V7 "Relyef" — qiya 3D relyefli sun'iy yo'ldosh xarita (20-dek muallif bergan namunadan FAQAT dizayn; mavzu/matn/ovoz olinmagan).
Dizayn: iliq kino-grade (tog'lar to'q sariq-jigarrang, vodiy yashil), qiya kamera + haqiqiy relyef (parallax DEM), chegaralar krem chiziq + porlash,
kerakli hudud firuza yarim-shaffof + firuza kontur, qora yorliq-kartochka (firuza nuqta, katta oq nom, kichik firuza davlat) + ingichka ko'rsatkich chiziq,
tepada chapda seriya nomi tilla + chiziq, rang legendasi (O'zbekiston firuza / Qirg'iziston qizil / Tojikiston sariq), yo'nalish pill'lari,
sana kartochkasi (katta tilla yil + izoh + qizil pill), ARXIV rasmlari (faqat ochiq manba: PD / CC, muallif + litsenziya ko'rsatiladi) —
gravyura/rasm xarita ustiga "multiply" bo'lib tushadi yoki polaroid kartochka, qora qutidagi subtitr (kalit so'z tilla), pastda manba qatori.
Ishlatish: mavzuga oid SPEC'ni o'zgartiring. Kerak: <MOS>.png/.geo (pipeline/fetch.py mosaic, z11–13) + <MOS>_dem.npy (pipeline/dem.py),
ne/ne_10m_admin_0_countries, out/wt.json (DEMO=1 bo'lsa wt.json shart emas).
Eslatma: Poppins'da '→' belgisi yo'q — matnda ishlatma (pill'lar orasidagi strelka arrow() bilan chiziladi).
Rasmlar FAQAT rasmiy manbadan (gov.uz, president.uz, vazirliklar, UzA, stat.uz, LoC — shartlari manba bilan foydalanishga ruxsat bersa) yoki ochiq litsenziyadan (Wikimedia Commons PD/CC): upload.wikimedia.org/wikipedia/commons/<h>/<hh>/<Fayl> (h = md5(fayl nomi)), User-Agent bilan; kredit+litsenziya kartochkada."""
import math, sys, json, os, cv2, numpy as np, shapefile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'; os.makedirs(OUT, exist_ok=True)
GF = '/usr/share/fonts/truetype/google-fonts/'
_FC = {}
def FB(n): return _FC.setdefault(('b', n), ImageFont.truetype(GF + 'Poppins-Bold.ttf', n))
def FM(n): return _FC.setdefault(('m', n), ImageFont.truetype(GF + 'Poppins-Medium.ttf', n))
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def back(u): u = min(1, max(0, u)); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def clip(u): return min(1, max(0, u))
TEAL = (64, 214, 186); CREAM = (246, 234, 206); GOLD = (240, 196, 98); RED = (238, 104, 86); YEL = (236, 200, 92); WHITE = (255, 255, 255)
BOX = (16, 18, 20)
COUNTRY = {'UZB': ("O'zbekiston", TEAL), 'KGZ': ("Qirg'iziston", RED), 'TJK': ("Tojikiston", YEL)}

# ============================== SPEC ==============================
SERIES = "HIDDEN ORIGINS"
MOS = 'fer'                                   # mozaika nomi (fer.png/.geo/_dem.npy)
EXAG = 2.2                                    # relyef bo'rttirish
DEMO = os.environ.get('DEMO') == '1' or not os.path.exists(f'{OUT}/wt.json')
if DEMO:  # NAMUNA (dizayn ko'rsatish uchun, joylanmaydi)
    txt = ("O'zbekistondan chiqib, yana O'zbekistonga borish uchun chegarani ikki marta kesib o'tasiz. Shohimardon atrofi butunlay Qirg'iziston. "
           "So'x ham xuddi shunday: atrofi Qirg'iziston, aholisi esa tojiklar. 1991-yilda bu chiziqlar davlat chegarasiga aylandi.")
    WT = []; t = .4
    for w in txt.split(): d_ = .2 + .045 * len(w); WT.append([round(t, 2), round(t + d_, 2), w]); t += d_ + (.3 if w[-1] in '.,' else .04)
else:
    WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 2.0, 2); END0 = VEND + .25
S = T
SOURCE = "Sentinel-2 cloudless 2024 © EOX (CC BY 4.0) · AWS Terrain Tiles · Natural Earth · Chegaralar umumlashtirilgan"
t_shoh = S('Shohimardon'); t_sox = S("So'x"); t_1991 = S('1991-yilda')
# kamera: (t, lon, lat, kenglik km, qiyalik gradus 0=tepadan)
KEYS = [(0, 71.62, 40.25, 70, 48), (t_shoh - .4, 71.70, 40.08, 52, 50), (t_shoh + .8, 71.74, 39.98, 30, 52), (t_sox - .5, 71.74, 39.98, 30, 52),
        (t_sox + .9, 71.10, 39.98, 42, 50), (t_1991 - .3, 71.10, 39.98, 42, 50), (t_1991 + 1.2, 71.40, 40.05, 95, 44), (DUR, 71.42, 40.06, 100, 44)]
# yorliqlar: (t0, t1, lon, lat, NOM, davlat ISO3)
LABELS = [(.3, t_shoh - .3, 71.47, 40.36, "VODIL", 'UZB'), (t_shoh - .2, t_sox - .3, 71.80, 39.985, "SHOHIMARDON", 'UZB'),
          (t_sox - .1, t_1991 - .3, 71.10, 40.02, "SO'X", 'UZB')]
# firuza to'ldiriladigan hududlar: (t0, t1, ISO3, bbox lon0,lon1,lat0,lat1) — ichidagi UZB eksklav halqalari
FILLS = [(t_shoh - .2, t_sox - .2, 'UZB', (71.6, 71.85, 39.88, 40.0)), (t_sox - .1, t_1991, 'UZB', (70.9, 71.3, 39.85, 40.2))]
LEGEND = (t_shoh - .3, END0)                  # rang legendasi qachon ko'rinadi
ROUTE = dict(t0=.2, t1=t_shoh - .3, pills=[("O'ZBEKISTON", TEAL), ("QIRG'IZISTON", RED), ("O'ZBEKISTON ", BOX)], title="VODIL  >  SHOHIMARDON",
             path=[(71.47, 40.36), (71.62, 40.22), (71.70, 40.12), (71.76, 40.03), (71.80, 39.985)])
DATE = dict(t0=t_1991 - .1, t1=END0, year="1991", line="CHIZIQLAR ENDI DAVLAT CHEGARASI", pill="YO'LDA 2 TA CHEGARA")
# ARXIV rasmlar (ochiq manba!): (t0, t1, fayl, 'stamp'|'card', lon, lat yoki ekran x,y, kenglik px, sarlavha, kredit)
IMAGES = [(t_shoh + 1.0, t_sox - .3, 'img/tomb.jpg', 'stamp', 71.83, 39.95, 330, "", ""),
          (t_1991 + 1.5, END0, 'img/tomb.jpg', 'card', 760, 640, 360, "1879", "«Niva» jurnali · Public domain")]
GOLDW = {'ikki', 'qirg\'iziston.', 'tojiklar.', 'chegarasiga'}
# ==================================================================

# ---------- texture: grade + hillshade ----------
z, X0, Y0 = map(int, open(D + MOS + '.geo').read().split())
TEX = cv2.imread(D + MOS + '.png'); DEM = np.load(D + MOS + '_dem.npy').astype(np.float32)
if DEM.shape != TEX.shape[:2]: DEM = cv2.resize(DEM, (TEX.shape[1], TEX.shape[0]))
DEM = cv2.GaussianBlur(DEM, (0, 0), 1.2)
def lonlat2tex(lon, lat):
    n = 2 ** z * 256; lat = np.radians(lat)
    return (np.asarray(lon) + 180) / 360 * n - X0 * 256, (1 - np.log(np.tan(lat) + 1 / np.cos(lat)) / math.pi) / 2 * n - Y0 * 256
_lat_c = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * (Y0 * 256 + TEX.shape[0] / 2) / (2 ** z * 256)))))
MPP = 40075016 * math.cos(math.radians(_lat_c)) / (2 ** z * 256)     # metr / tekstura px
def grade(img, dem):
    gy, gx = np.gradient(dem / MPP * 1.6); az, alt = math.radians(315), math.radians(42)
    sl = np.pi / 2 - np.arctan(np.hypot(gx, gy)); asp = np.arctan2(-gx, gy)
    hs = np.clip(np.sin(alt) * np.sin(sl) + np.cos(alt) * np.cos(sl) * np.cos(az - asp), 0, 1)
    f = img.astype(np.float32) / 255
    hsv = cv2.cvtColor((f * 255).astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.55 + 16, 0, 255); f = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) / 255
    f = f * np.array([.70, .90, 1.20], np.float32)                   # iliq (BGR): to'q sariq tog'lar
    sh = (.38 + .95 * hs)[..., None]; f = f * sh + np.array([.02, .03, .06]) * (1 - sh)
    f = np.clip((f - .03) * 1.12, 0, 1) ** .92
    return (f * 255).astype(np.uint8)
TEXG = grade(TEX, DEM)
PYR = [TEXG]; DEMP = [DEM]
for _ in range(3): PYR.append(cv2.pyrDown(PYR[-1])); DEMP.append(cv2.resize(DEMP[-1], (PYR[-1].shape[1], PYR[-1].shape[0]), interpolation=cv2.INTER_AREA))

# ---------- borders ----------
RINGS = {}  # iso -> [ (N,2) lon/lat ]
r = shapefile.Reader(D + 'ne/ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
lo0, la1 = 0, 0
for sr in r.iterShapeRecords():
    d = dict(zip(fl, sr.record)); iso = d['ADM0_A3']
    if iso not in COUNTRY and iso not in ('AFG', 'KAZ', 'TKM', 'CHN'): continue
    pts = np.array(sr.shape.points); parts = list(sr.shape.parts) + [len(pts)]
    for a, b in zip(parts, parts[1:]):
        P = pts[a:b]
        tx, ty = lonlat2tex(P[:, 0], P[:, 1])
        if tx.max() < -200 or ty.max() < -200 or tx.min() > TEX.shape[1] + 200 or ty.min() > TEX.shape[0] + 200: continue
        # densify so the parallax follows terrain
        Q = [P[0]]
        for p0, p1 in zip(P, P[1:]):
            n = max(1, int(np.hypot(*(p1 - p0)) / .004)); Q += [p0 + (p1 - p0) * k / n for k in range(1, n + 1)]
        RINGS.setdefault(iso, []).append(np.array(Q))

# ---------- camera (perspective + DEM parallax) ----------
def cam(t):
    for (t0, *a), (t1, *b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            u = ease((t - t0) / max(t1 - t0, 1e-6)); v = [a[i] + (b[i] - a[i]) * u for i in (0, 1, 3)]
            w = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * u); return v[0], v[1], w, v[2]
    k = KEYS[-1]; return k[1], k[2], k[3], k[4]
FOC = 1.35 * H; HC = H * .56
def view(t):
    lon, lat, wkm, pitch = cam(t); cx, cy = lonlat2tex(lon, lat); s = W / (wkm * 1000 / MPP)   # ekran px / tekstura px (markazda)
    return float(cx), float(cy), s, math.radians(pitch)
def elev_at(tx, ty):
    return cv2.remap(DEM, np.float32(tx).reshape(1, -1), np.float32(ty).reshape(1, -1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).ravel()
def project(tx, ty, v):  # tekstura px -> ekran (relyef bilan)
    cx, cy, s, p = v; hz = elev_at(tx, ty) / MPP * s * EXAG
    U = (np.asarray(tx) - cx) * s; V = (np.asarray(ty) - cy) * s
    yp = V * math.cos(p) - hz * math.sin(p); zp = FOC + V * math.sin(p) - hz * math.cos(p)
    zp = np.maximum(zp, 40)
    return np.stack([W / 2 + U * FOC / zp, HC + yp * FOC / zp], 1), zp
def ll2scr(lon, lat, v):
    tx, ty = lonlat2tex(np.atleast_1d(lon), np.atleast_1d(lat)); return project(tx, ty, v)[0]
GY, GX = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32) * 2
def render_map(v):
    cx, cy, s, p = v
    q = (GY - HC) / FOC; sx = GX - W / 2
    lvl = 0 if s > .6 else 1 if s > .3 else 2 if s > .15 else 3; f = 2 ** lvl
    den = math.cos(p) - q * math.sin(p); den = np.where(den < .05, .05, den)
    Vg = q * FOC / den; zp = FOC + Vg * math.sin(p); tx = cx + sx * zp / FOC / s; ty = cy + Vg / s
    for _ in range(3):  # parallax iteratsiya
        hz = cv2.remap(DEMP[lvl], (tx / f).astype(np.float32), (ty / f).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) / MPP * s * EXAG
        Vg = (q * FOC - q * hz * math.cos(p) + hz * math.sin(p)) / den
        zp = FOC + Vg * math.sin(p) - hz * math.cos(p); tx = cx + sx * zp / FOC / s; ty = cy + Vg / s
    mx = cv2.resize((tx / f).astype(np.float32), (W, H)); my = cv2.resize((ty / f).astype(np.float32), (W, H))
    img = cv2.remap(PYR[lvl], mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return img

VIG = None
def finish(img):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        v = 1 - .55 * np.clip(((xx - W / 2) / (W * .78)) ** 2 + ((yy - H * .55) / (H * .7)) ** 2, 0, 1)
        haze = np.clip((yy - 80) / 520, 0, 1) * .5 + .5; bot = .55 + .45 * np.clip((H - 40 - yy) / 300, 0, 1)
        VIG = (v * haze * bot).astype(np.float32)[..., None]
    return np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)

def glow_lines(img, polys, col, width, glow=.55):
    if not polys: return img
    sm = np.zeros((H // 4, W // 4), np.uint8); cv2.polylines(sm, [np.int32(p / 4 * 8) for p in polys], False, 255, max(1, width // 2), cv2.LINE_AA, 3)
    g = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 4), (W, H)).astype(np.float32)[..., None] / 255 * glow
    img = np.clip(img + g * np.array(col[::-1], np.float32), 0, 255).astype(np.uint8)
    cv2.polylines(img, [np.int32(p * 8) for p in polys], False, col[::-1], width, cv2.LINE_AA, 3)
    return img
def in_bbox(R, bb): return R[:, 0].min() >= bb[0] - .01 and R[:, 0].max() <= bb[1] + .01 and R[:, 1].min() >= bb[2] - .01 and R[:, 1].max() <= bb[3] + .01

# ---------- archive images ----------
_IMC = {}
def load_img(path, mode):
    if (path, mode) in _IMC: return _IMC[(path, mode)]
    im = cv2.imread(D + path); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
    if mode == 'stamp':  # gravyura/foto -> xarita ustida oval chizma (siyoh sepiya, chetlari erib ketadi)
        h_, w_ = g.shape; g = g[int(h_ * .02):int(h_ * .9), int(w_ * .02):int(w_ * .98)]; h_, w_ = g.shape
        a = np.clip((255 - g.astype(np.float32)) * 1.15, 0, 255)
        yy, xx = np.mgrid[0:h_, 0:w_]; m = np.clip(1.6 - 1.6 * np.sqrt(((xx - w_ / 2) / (w_ / 2)) ** 2 + ((yy - h_ / 2) / (h_ / 2)) ** 2), 0, 1)
        a = (a * m * .85).astype(np.uint8); rgb = np.zeros((h_, w_, 3), np.uint8); rgb[:] = (28, 40, 58)
        out = np.dstack([rgb, a])
    else:  # polaroid uchun sepiya foto
        f = g.astype(np.float32)[..., None] / 255; out = np.clip(f * np.array([150, 190, 230]) + np.array([20, 22, 28]), 0, 255).astype(np.uint8)
    _IMC[(path, mode)] = out; return out

def ctext(d, y, s, f, col, a, x=W / 2, sw=0):
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(0, 0, 0, a))
def label(d, x, y, px, py, name, iso, a):
    if a <= 0: return
    sub = COUNTRY[iso][0].upper(); f1, f2 = FB(42), FB(22); w = max(d.textlength(name, font=f1), d.textlength(sub, font=f2)) + 92
    bx, by = x - w / 2, y - 52
    d.line([(px, py), (x, y + 44)], fill=TEAL + (a,), width=3)
    d.ellipse([px - 8, py - 8, px + 8, py + 8], outline=TEAL + (a,), width=3, fill=(255, 255, 255, a))
    d.rounded_rectangle([bx, by, bx + w, by + 100], 16, fill=BOX + (int(a * .88),))
    d.ellipse([bx + 24, by + 32, bx + 42, by + 50], fill=COUNTRY[iso][1] + (a,))
    d.text((bx + 58, by + 8), name, font=f1, fill=WHITE + (a,)); d.text((bx + 60, by + 62), sub, font=f2, fill=COUNTRY[iso][1] + (a,))
def arrow(d, x0, y, x1, a, col=(235, 235, 235)):
    d.line([(x0, y), (x1 - 4, y)], fill=col + (a,), width=4); d.polygon([(x1, y), (x1 - 12, y - 9), (x1 - 12, y + 9)], fill=col + (a,))
def pill(d, x, y, s, f, bg, fg, a, outline=None):
    tw = d.textlength(s, font=f); d.rounded_rectangle([x - tw / 2 - 22, y, x + tw / 2 + 22, y + f.size + 22], 12, fill=bg + (int(a * .95),), outline=outline, width=2)
    d.text((x - tw / 2, y + 9), s, font=f, fill=fg + (a,)); return tw + 44

SUBF = FB(54)
_MD = ImageDraw.Draw(Image.new('RGB', (8, 8)))
def build_lines():
    L = []; cur = []
    for w in WT:
        if cur and _MD.textlength(' '.join(x[2] for x in cur + [w]), font=SUBF) > W - 170: L.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or w[2][-1] in '.,?!—': L.append(cur); cur = []
    if cur: L.append(cur)
    return L
SUBS = build_lines()
def subtitle(d, t):
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .2: line = L
    if not line or t >= END0: return
    ws = [w[2] for w in line]; sp = d.textlength(' ', font=SUBF)
    tw = sum(d.textlength(w, font=SUBF) for w in ws) + sp * (len(ws) - 1); x = W / 2 - tw / 2; y = 1360
    a0 = int(255 * clip((t - line[0][0] + .1) / .12))
    d.rounded_rectangle([x - 34, y - 18, x + tw + 34, y + SUBF.size + 32], 18, fill=BOX + (int(a0 * .86),))
    for w, (t0, _, _) in zip(ws, line):
        col = GOLD if (clean(w) in {clean(g) for g in GOLDW} or any(c.isdigit() for c in w)) else WHITE
        d.text((x, y), w, font=SUBF, fill=col + (a0 if t >= t0 - .05 else int(a0 * .45),)); x += d.textlength(w, font=SUBF) + sp

def frame(t):
    v = view(t); img = render_map(v)
    # fills (teal) under borders
    for t0, t1, iso, bb in FILLS:
        k = ease((t - t0) / .5) * (1 - ease((t - t1) / .5))
        if k <= 0: continue
        lay = img.copy(); polys = [ll2scr(R[:, 0], R[:, 1], v) for R in RINGS.get(iso, []) if in_bbox(R, bb)]
        for P in polys: cv2.fillPoly(lay, [np.int32(P * 8)], (150, 190, 70), cv2.LINE_AA, 3)
        img = cv2.addWeighted(img, 1 - .5 * k, lay, .5 * k, 0)
        img = glow_lines(img, [np.vstack([P, P[:1]]) for P in polys], (int(TEAL[0] * k + 0), int(TEAL[1] * k), int(TEAL[2] * k)), 4, .6 * k)
    img = finish(img)
    # borders (cream + glow)
    polys = []
    for iso in ('UZB', 'KGZ', 'TJK'):
        for R in RINGS.get(iso, []):
            P = ll2scr(R[:, 0], R[:, 1], v)
            if (P[:, 0].max() < -50 or P[:, 0].min() > W + 50 or P[:, 1].max() < -50 or P[:, 1].min() > H + 50): continue
            polys.append(np.vstack([P, P[:1]]))
    img = glow_lines(img, polys, CREAM, 5, .5)
    # route (animated dashed + moving dot)
    if ROUTE and ROUTE['t0'] < t < ROUTE['t1'] + .4:
        R = np.array(ROUTE['path']); Q = [R[0]]
        for p0, p1 in zip(R, R[1:]): Q += [p0 + (p1 - p0) * k / 20 for k in range(1, 21)]
        P = ll2scr(np.array(Q)[:, 0], np.array(Q)[:, 1], v); n = max(2, int(len(P) * ease((t - ROUTE['t0'] - .3) / 2.2)))
        a = clip((ROUTE['t1'] + .4 - t) / .4)
        for i in range(0, n - 1, 2): cv2.line(img, tuple(np.int32(P[i] * 8)), tuple(np.int32(P[i + 1] * 8)), (255, 255, 255), 3, cv2.LINE_AA, 3)
        cv2.circle(img, tuple(np.int32(P[n - 1])), int(10 * a), TEAL[::-1], -1, cv2.LINE_AA)
    # archive stamps on map
    for t0, t1, path, mode, lon, lat, wpx, cap, cred in IMAGES:
        if mode != 'stamp' or not (t0 < t < t1 + .3): continue
        k = back((t - t0) / .5) * (1 - ease((t - t1) / .3))
        if k <= 0: continue
        st = load_img(path, 'stamp'); sc = wpx * k / st.shape[1]; st = cv2.resize(st, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        x, y = ll2scr(lon, lat, v)[0]; x0, y0 = int(x - st.shape[1] / 2), int(y - st.shape[0])
        xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + st.shape[1]), min(H, y0 + st.shape[0])
        if xb > xa and yb > ya:
            s_ = st[ya - y0:yb - y0, xa - x0:xb - x0]; al = s_[..., 3:4].astype(np.float32) / 255 * .92
            img[ya:yb, xa:xb] = (img[ya:yb, xa:xb] * (1 - al) + s_[..., :3] * al).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA')
    # header
    d.text((58, 70), SERIES, font=FB(30), fill=GOLD + (235,)); x1 = 58 + d.textlength(SERIES, font=FB(30)) + 18
    for i in range(int(x1), W - 58, 4): d.line([(i, 92), (i + 3, 92)], fill=GOLD + (int(220 * (1 - (i - x1) / (W - x1))),), width=2)
    if LEGEND[0] < t < LEGEND[1]:
        a = int(255 * clip((t - LEGEND[0]) / .3)); f = FB(24); items = [COUNTRY[k] for k in ('UZB', 'KGZ', 'TJK')]
        tot = sum(d.textlength(n, font=f) + 52 for n, _ in items); x = W / 2 - tot / 2
        for n, c in items:
            d.rounded_rectangle([x, 140, x + 18, 158], 4, fill=c + (a,)); d.text((x + 26, 132), n, font=f, fill=WHITE + (a,)); x += d.textlength(n, font=f) + 52
    if ROUTE and ROUTE['t0'] < t < ROUTE['t1']:
        a = int(255 * clip((t - ROUTE['t0']) / .3) * clip((ROUTE['t1'] - t) / .3))
        pill(d, W / 2, 150, ROUTE['title'], FB(26), BOX, TEAL, a, outline=(60, 64, 70, a))
        f = FB(26); ws = [d.textlength(s, font=f) + 44 for s, _ in ROUTE['pills']]; x = W / 2 - (sum(ws) + 60 * (len(ws) - 1)) / 2
        for (s, c), w_ in zip(ROUTE['pills'], ws):
            pill(d, x + w_ / 2, 250, s, f, c, (16, 18, 20) if c != BOX else WHITE, a, outline=(TEAL + (a,)) if c == BOX else None); x += w_
            if (s, c) != ROUTE['pills'][-1]: arrow(d, x + 12, 272, x + 48, a)
            x += 60
    for t0, t1, lon, lat, name, iso in LABELS:
        if t0 < t < t1 + .3:
            a = int(255 * clip((t - t0) / .3) * clip((t1 + .3 - t) / .3)); px, py = ll2scr(lon, lat, v)[0]
            label(d, px - 120 if px > W / 2 else px + 120, py - 190, px, py, name, iso, a)
    if DATE and DATE['t0'] < t < DATE['t1']:
        a = int(255 * clip((t - DATE['t0']) / .3)); sc = 1 + .3 * (1 - back((t - DATE['t0']) / .45))
        ctext(d, 300 - 40 * (sc - 1), DATE['year'], FB(int(130 * sc)), GOLD, a, sw=2); ctext(d, 460, DATE['line'], FB(28), WHITE, a, sw=1)
        if DATE.get('pill') and t > DATE['t0'] + .6: pill(d, W / 2, 510, DATE['pill'], FB(30), RED, WHITE, int(255 * clip((t - DATE['t0'] - .6) / .25)))
    # polaroid cards
    for t0, t1, path, mode, x, y, wpx, cap, cred in IMAGES:
        if mode != 'card' or not (t0 < t < t1): continue
        k = back((t - t0) / .5); a = int(255 * clip((t - t0) / .25))
        ph = load_img(path, 'card'); sc = wpx * k / ph.shape[1]; ph = cv2.resize(ph, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
        card = Image.new('RGBA', (ph.shape[1] + 28, ph.shape[0] + 110), (246, 242, 232, a)); card.paste(Image.fromarray(cv2.cvtColor(ph, cv2.COLOR_BGR2RGB)), (14, 14))
        cd = ImageDraw.Draw(card); cd.text((16, ph.shape[0] + 24), cap, font=FB(int(30 * k) or 1), fill=(20, 20, 20, a)); cd.text((16, ph.shape[0] + 66), cred, font=FM(max(1, int(18 * k))), fill=(90, 90, 90, a))
        card = card.rotate(-3, expand=True, resample=Image.BICUBIC); im.alpha_composite(card, (int(x - card.width / 2), int(y)))
    subtitle(d, t)
    d.text((W - 160, H - 112), "@xu11as", font=FB(24), fill=(255, 255, 255, 200))
    ctext(d, H - 50, SOURCE, FM(16), (225, 220, 210), 150)
    out = cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)
    if t >= END0:
        k = ease((t - END0) / .35); out = cv2.convertScaleAbs(out, alpha=1 - .55 * k)
        pi = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(pi, 'RGBA'); a = int(255 * k)
        d.rounded_rectangle([110, 740, 970, 1100], 28, fill=BOX + (int(a * .92),))
        pill(d, W / 2, 780, SERIES, FB(26), GOLD, (16, 16, 18), a); ctext(d, 850, "@xu11as", FB(96), WHITE, a)
        ctext(d, 990, "IZOHDA YOZING  ·  OBUNA BO'LING", FB(32), TEAL, a)
        out = cv2.cvtColor(np.asarray(pi), cv2.COLOR_RGB2BGR)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print(DUR); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
