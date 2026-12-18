import math, sys, cv2, numpy as np, shapefile
from shapely.geometry import shape
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FD = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(FD + n, s)
fK, fBig, fL, fS, fT, fXS = font('Inter-Bold.otf', 34), font('Inter-ExtraBold.otf', 70), font('Inter-ExtraBold.otf', 40), font('Inter-Bold.otf', 48), font('Inter-ExtraBold.otf', 44), font('Inter-Bold.otf', 22)
MONO = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 28)
HAND = ImageFont.truetype('fonts/Caveat-Bold.ttf', 92)
HANDs = ImageFont.truetype('fonts/Caveat-Bold.ttf', 64)
ORANGE = (255, 166, 61)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))

def wrap(d, text, f, maxw):
    lines, cur = [], ''
    for w in text.split():
        tt = (cur + ' ' + w).strip()
        if d.textlength(tt, font=f) > maxw and cur: lines.append(cur); cur = w
        else: cur = tt
    return lines + [cur]

def chrome(d, t, tag, hook, subs, accent=ORANGE, dark=False):
    """common overlay: style tag, hook typed on, subtitles typed on, handle"""
    d.rectangle([60, 150, 120, 156], fill=accent)
    d.text((60, 170), tag, font=fK, fill=accent)
    n = int(len(hook) * clip(t / 1.4)); y = 225; c = 0
    col = (20, 22, 26) if dark else (246, 238, 224)
    for ln in wrap(d, hook, fBig, W - 120):
        d.text((60, y), ln[:max(0, n - c)], font=fBig, fill=col, stroke_width=0 if dark else 2, stroke_fill=(0, 0, 0, 120)); c += len(ln) + 1; y += 86
    for a0, a1, tx in subs:
        if a0 <= t < a1:
            n = int(len(tx) * clip((t - a0) / .6))
            ls = wrap(d, tx, fS, W - 170); y = 1560
            d.rectangle([60, 1560, 68, 1560 + 64 * len(ls) - 8], fill=accent)
            c = 0
            for ln in ls:
                d.text((92, y), ln[:max(0, n - c)], font=fS, fill=col if dark else (255, 255, 255), stroke_width=0 if dark else 3, stroke_fill=(0, 0, 0, 160)); c += len(ln) + 1; y += 64
    d.text((W - 210, H - 120), "@xu11as", font=fT, fill=(40, 40, 46, 230) if dark else (255, 255, 255, 220))

def merc(lon, lat, z, X0, Y0):
    x = (lon + 180) / 360 * 2**z; r = math.radians(lat)
    y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2**z
    return ((x - X0) * 256, (y - Y0) * 256)

def countries(path, codes):
    r = shapefile.Reader(path); fl = [f.name for f in r.fields[1:]]; out = {}
    for sr in r.iterShapeRecords():
        d = dict(zip(fl, sr.record))
        if codes is None or d['ADM0_A3'] in codes:
            g = shape(sr.shape.__geo_interface__)
            out[d['ADM0_A3']] = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
    return out

def vignette(strength=.55):
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - strength * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2, 0, 1)
    return cv2.merge([v.astype(np.float32)] * 3)
VIG = vignette()
TOP = (0.3 + 0.7 * np.clip((np.arange(H) - 120) / 480, 0, 1)).astype(np.float32)[:, None, None]

# ---------------- 1. Satellite briefing: Aral ----------------
class Aral:
    dur = 7.0
    def __init__(self):
        z, X0, Y0 = map(int, open('aral2016.geo').read().split())
        self.p = lambda lo, la: merc(lo, la, z, X0, Y0)
        def grade(im):
            im = cv2.convertScaleAbs(im, alpha=1.05, beta=-10)
            g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
            return cv2.addWeighted(im, .45, g, .55, 0)
        self.ims = [grade(cv2.imread(f'aral{y}.png')) for y in (2016, 2020, 2024)]
        r = shapefile.Reader('lh/ne_10m_lakes_historic.shp')
        g = shape(r.shape(0).__geo_interface__)
        ps = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
        self.shore = [np.array([self.p(*c) for c in q.exterior.coords], np.float32) for q in ps if q.area > .05]
        self.c = self.p(59.9, 45.0)
    def frame(self, t):
        s = 0.92 + 0.08 * ease(t / self.dur); cx, cy = self.c
        A = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s + 60]])
        # year crossfades: 2016 [0,2.2] -> 2020 [2.6,4.2] -> 2024 [4.6,..]
        k1, k2 = ease((t - 2.0) / .7), ease((t - 4.0) / .7)
        base = cv2.addWeighted(self.ims[0], 1 - k1, self.ims[1], k1, 0)
        base = cv2.addWeighted(base, 1 - k2, self.ims[2], k2, 0)
        img = cv2.warpAffine(base, A, (W, H), borderMode=cv2.BORDER_REFLECT).astype(np.float32)
        img = np.clip(img * VIG * TOP, 0, 255).astype(np.uint8)
        # grid
        for gx in range(0, W, 120): cv2.line(img, (gx, 0), (gx, H), (255, 255, 255), 1, cv2.LINE_AA)
        img = cv2.addWeighted(img, 1, np.zeros_like(img), 0, 0)
        # 1960 shore dashed
        if t > 0.8:
            k = ease((t - .8) / 1.2)
            for sh in self.shore:
                p = sh * s + [W / 2 - cx * s, H / 2 - cy * s + 60]; n = int(len(p) * k)
                for i in range(0, n - 1, 2):
                    cv2.line(img, tuple(np.int32(p[i])), tuple(np.int32(p[i + 1])), (200, 220, 235), 3, cv2.LINE_AA)
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        year = 2016 if t < 2.35 else 2020 if t < 4.35 else 2024
        d.text((60, 470), str(year), font=font('Inter-Bold.otf', 150), fill=(255, 255, 255))
        d.text((64, 640), "Sentinel-2 · EOX cloudless", font=MONO, fill=(200, 200, 200))
        # timeline 1960..2024
        x0, x1, ty = 64, 520, 700
        d.line([x0, ty, x1, ty], fill=(255, 255, 255, 120), width=2)
        for yr in (1960, 2016, 2020, 2024):
            xx = x0 + (yr - 1960) / 64 * (x1 - x0); d.line([xx, ty - 8, xx, ty + 8], fill=(255, 255, 255, 160), width=2)
        xx = x0 + (year - 1960) / 64 * (x1 - x0); d.ellipse([xx - 9, ty - 9, xx + 9, ty + 9], fill=ORANGE)
        d.text((x0, ty + 14), "1960", font=MONO, fill=(200, 200, 200)); d.text((x1 - 70, ty + 14), "2024", font=MONO, fill=(200, 200, 200))
        if t > 1.6:
            a = int(255 * clip((t - 1.6) / .5))
            x, y = self.p(61.2, 45.9); x = x * s + W / 2 - cx * s; y = y * s + H / 2 - cy * s + 60
            d.text((x - 330, y - 50), "1960 YILGI QIRG'OQ", font=MONO, fill=(220, 235, 245, a))
        chrome(d, t, "SUN'IY YO'LDOSH BRIFINGI · OROL", "Orol dengizi qayerga g'oyib bo'ldi?",
               [(1.6, 4.0, "1960: dunyodagi 4-eng katta ko'l edi."), (4.0, 7.0, "Daryolar paxtaga burilgach, dengiz qurib bormoqda.")])
        d.text((60, H - 110), "Imagery: Sentinel-2 cloudless © EOX · Shore 1960: Natural Earth", font=fXS, fill=(255, 255, 255, 150))
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------- 2. Dark data map: double-landlocked ----------------
class DarkMap:
    dur = 7.0
    def __init__(self):
        self.cs = countries('ne50/ne_50m_admin_0_countries.shp', None)
        self.lon0, self.lat0, self.sc = 64.0, 40.0, 48.0   # px per degree
        # procedural contour background
        rng = np.random.default_rng(3); n = cv2.resize(rng.random((24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
        n = cv2.GaussianBlur(n, (0, 0), 30); n = (n - n.min()) / (n.max() - n.min())
        bg = np.full((H, W, 3), (24, 20, 18), np.uint8)
        q = (n * 22).astype(np.uint8); edges = cv2.Canny(q * 10, 5, 10)
        bg[edges > 0] = (52, 46, 40); self.bg = bg
        self.land = countries('ne50/ne_50m_admin_0_countries.shp', None)
    def pr(self, lo, la, s=1.0, cx=0, cy=0):
        return ((lo - self.lon0 - cx) * self.sc * s * math.cos(math.radians(41)) + W / 2, -(la - self.lat0 - cy) * self.sc * s + H / 2 + 80)
    def frame(self, t):
        s = 1.0 + 0.25 * ease((t - .3) / 3)
        img = self.bg.copy()
        glow = np.zeros((H // 2, W // 2, 3), np.uint8)
        land_layer = np.zeros_like(img)
        for code, ps in self.land.items():
            for p in ps:
                pts = np.array([self.pr(*c, s) for c in p.exterior.coords], np.float32)
                if pts[:, 0].max() < -200 or pts[:, 0].min() > W + 200 or pts[:, 1].max() < -200 or pts[:, 1].min() > H + 200: continue
                cv2.fillPoly(land_layer, [np.int32(pts * 4)], (46, 42, 40), cv2.LINE_AA, 2)
                cv2.polylines(land_layer, [np.int32(pts * 4)], True, (80, 74, 70), 2, cv2.LINE_AA, 2)
        img = cv2.max(img, land_layer)
        ring = ['KAZ', 'KGZ', 'TJK', 'AFG', 'TKM']
        kU = ease((t - .6) / .8); kR = ease((t - 2.4) / .8)
        for code, k, col in [('UZB', kU, (255, 140, 40))] + [(c, kR, (70, 90, 235)) for c in ring]:
            if k <= 0: continue
            for p in self.cs[code]:
                pts = np.array([self.pr(*c, s) for c in p.exterior.coords], np.float32)
                fa = .8 if code == 'UZB' else .35
                fill = img.copy(); cv2.fillPoly(fill, [np.int32(pts * 4)], tuple(int(v * .45) for v in col), cv2.LINE_AA, 2)
                img = cv2.addWeighted(img, 1 - fa * k, fill, fa * k, 0)
                cv2.polylines(img, [np.int32(pts * 4)], True, col, 3, cv2.LINE_AA, 2)
                cv2.polylines(glow, [np.int32(pts / 2)], True, tuple(int(v * k) for v in col), 6, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), 7)
        img = cv2.add(img, cv2.resize(glow, (W, H)))
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        def lab(lo, la, tx, col, a):
            if a <= 0: return
            x, y = self.pr(lo, la, s); tw = d.textlength(tx, font=MONO)
            d.text((x - tw / 2, y - 16), tx, font=MONO, fill=col + (int(255 * a),))
        lab(63.5, 41.6, "O'ZBEKISTON", (255, 200, 150), kU)
        for lo, la, tx in [(67, 48, "QOZOG'ISTON"), (59, 39.2, "TURKMANISTON"), (66, 34, "AFG'ONISTON"), (71.2, 38.7, "TOJ."), (74.5, 41.6, "QIRG'.")]:
            lab(lo, la, tx, (170, 190, 255), kR)
        if t > 4.2:
            a = clip((t - 4.2) / .5)
            box = [60, 1340, 420, 1500]
            d.rounded_rectangle(box, 18, fill=(30, 30, 36, int(230 * a)), outline=ORANGE + (int(255 * a),), width=3)
            d.text((box[0] + 24, box[1] + 18), "IKKINCHISI:", font=MONO, fill=(200, 200, 200, int(255 * a)))
            d.text((box[0] + 24, box[1] + 60), "Lixtenshteyn", font=fL, fill=(255, 255, 255, int(255 * a)))
        chrome(d, t, "G'ALATI GEOGRAFIYA · DATA", "Dengizga chiqish uchun 2 ta chegara kesib o'tish kerak",
               [(1.0, 3.6, "O'zbekistonning barcha qo'shnilari ham dengizsiz."), (3.6, 7.0, "Dunyoda bunday davlat faqat ikkita.")])
        d.text((60, H - 110), "Borders: Natural Earth", font=fXS, fill=(255, 255, 255, 150))
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------- 3. Globe ----------------
def ll2v(lo, la):
    lo, la = math.radians(lo), math.radians(la)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
class Globe:
    dur = 7.0
    def __init__(self):
        # land mask equirect 1440x720
        m = np.zeros((720, 1440), np.uint8)
        r = shapefile.Reader('land/ne_50m_land.shp')
        for sh in r.shapes():
            pts = np.array(sh.points); parts = list(sh.parts) + [len(pts)]
            for a, b in zip(parts, parts[1:]):
                q = pts[a:b]; cv2.fillPoly(m, [np.int32(np.c_[(q[:, 0] + 180) * 4, (90 - q[:, 1]) * 4])], 255)
        self.mask = m
        # dot lattice (fibonacci sphere)
        N = 26000; i = np.arange(N) + .5
        la = np.degrees(np.arcsin(1 - 2 * i / N)); lo = (np.degrees(math.pi * (1 + 5 ** .5) * i) % 360) - 180
        self.lo, self.la = lo, la
        self.isl = m[np.clip(((90 - la) * 4).astype(int), 0, 719), np.clip(((lo + 180) * 4).astype(int), 0, 1439)] > 0
        self.v = np.stack([np.cos(np.radians(la)) * np.cos(np.radians(lo)), np.cos(np.radians(la)) * np.sin(np.radians(lo)), np.sin(np.radians(la))], 1)
        rng = np.random.default_rng(1); self.tone = rng.random(N)
        A, B = ll2v(69.24, 41.31), ll2v(-73.78, 40.64)
        om = math.acos(np.clip(A @ B, -1, 1)); self.dist = om * 6371
        self.arc = np.array([(math.sin((1 - u) * om) * A + math.sin(u * om) * B) / math.sin(om) for u in np.linspace(0, 1, 200)])
        self.A, self.B = A, B
    def rot(self, lon_c, lat_c):
        lo, la = math.radians(lon_c), math.radians(lat_c)
        Rz = np.array([[math.cos(-lo), -math.sin(-lo), 0], [math.sin(-lo), math.cos(-lo), 0], [0, 0, 1]])
        Ry = np.array([[math.cos(la), 0, math.sin(la)], [0, 1, 0], [-math.sin(la), 0, math.cos(la)]])
        return Ry @ Rz
    def frame(self, t):
        u = ease(t / 6.0)
        lonc = 60 + (-10 - 60) * u; latc = 45 + 18 * math.sin(u * math.pi) * 0 + 20 * u
        R = self.rot(lonc, latc); P = self.v @ R.T
        rad = 470; cx, cy = W / 2, H / 2 + 60
        vis = P[:, 0] > 0
        x = cx + P[vis, 1] * rad; y = cy - P[vis, 2] * rad; dep = P[vis, 0]
        img = np.full((H, W, 3), (26, 20, 16), np.uint8)
        g = np.zeros((H, W, 3), np.uint8); cv2.circle(g, (int(cx), int(cy)), rad + 30, (90, 70, 40), -1, cv2.LINE_AA)
        img = cv2.add(img, cv2.GaussianBlur(g, (0, 0), 40))
        cv2.circle(img, (int(cx), int(cy)), rad, (60, 48, 30), -1, cv2.LINE_AA)
        land = self.isl[vis]; tone = self.tone[vis]
        order = np.argsort(dep)
        for j in order:
            sz = 1.5 + 3.2 * dep[j]
            if land[j]:
                c = (int(205 + 30 * tone[j]), int(225 + 25 * tone[j]), int(235 + 20 * tone[j]))
            else:
                c = (int(130 + 30 * tone[j]), int(110 + 20 * tone[j]), int(55 + 15 * tone[j]))
            c = tuple(int(v * (0.45 + 0.55 * dep[j])) for v in c)
            cv2.rectangle(img, (int(x[j] * 4 - sz * 4), int(y[j] * 4 - sz * 4)), (int(x[j] * 4 + sz * 4), int(y[j] * 4 + sz * 4)), c, -1, cv2.LINE_AA, 2)
        # arc
        k = ease((t - 1.0) / 2.5)
        Pa = self.arc @ R.T; n = int(len(Pa) * k)
        glow = np.zeros((H // 2, W // 2, 3), np.uint8)
        for i in range(max(0, n - 1)):
            if Pa[i, 0] > 0 and Pa[i + 1, 0] > 0:
                p1 = (cx + Pa[i, 1] * rad * 1.02, cy - Pa[i, 2] * rad * 1.02); p2 = (cx + Pa[i + 1, 1] * rad * 1.02, cy - Pa[i + 1, 2] * rad * 1.02)
                cv2.line(img, (int(p1[0] * 4), int(p1[1] * 4)), (int(p2[0] * 4), int(p2[1] * 4)), (61, 166, 255), 6, cv2.LINE_AA, 2)
                cv2.line(glow, (int(p1[0] / 2), int(p1[1] / 2)), (int(p2[0] / 2), int(p2[1] / 2)), (61, 166, 255), 6, cv2.LINE_AA)
        img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 6), (W, H)))
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        for V, name in ((self.A, "Toshkent"), (self.B, "Nyu-York")):
            q = R @ V
            if q[0] > 0.05:
                px, py = cx + q[1] * rad, cy - q[2] * rad
                d.ellipse([px - 10, py - 10, px + 10, py + 10], fill=(255, 255, 255), outline=ORANGE, width=4)
                tw = d.textlength(name, font=fL)
                d.rounded_rectangle([px - tw / 2 - 14, py + 18, px + tw / 2 + 14, py + 72], 10, fill=(20, 20, 24, 220))
                d.text((px - tw / 2, py + 22), name, font=fL, fill=(255, 255, 255))
        if t > 3.6:
            a = clip((t - 3.6) / .5); tx = f"≈ {int(round(self.dist, -2)):,} km".replace(',', ' ')
            tw = d.textlength(tx, font=fT)
            d.rounded_rectangle([W / 2 - tw / 2 - 22, 1320, W / 2 + tw / 2 + 22, 1392], 14, fill=(255, 255, 255, int(240 * a)))
            d.text((W / 2 - tw / 2, 1330), tx, font=fT, fill=(20, 20, 24, int(255 * a)))
        chrome(d, t, "GLOBUS · MASOFA", "Nega samolyot Nyu-Yorkka shimol orqali uchadi?",
               [(1.2, 4.0, "Tekis xaritada bu yo'l aylanma ko'rinadi."), (4.0, 7.0, "Globusda esa aynan shu eng qisqa yo'l.")])
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------- 4. Aviation contour: Lukla ----------------
def dem(name):
    d = cv2.imread(f'{name}.png').astype(np.float32)
    return d[..., 2] * 256 + d[..., 1] + d[..., 0] / 256 - 32768
class Aviation:
    dur = 7.0
    def __init__(self):
        e = cv2.GaussianBlur(dem('lukla'), (0, 0), 1.2)
        z, X0, Y0 = map(int, open('lukla.geo').read().split()); self.p = lambda lo, la: merc(lo, la, z, X0, Y0)
        S = 2  # upscale for smoother contours
        e2 = cv2.resize(e, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)
        top = np.zeros((e2.shape[0], e2.shape[1], 3), np.uint8); top[:] = (30, 26, 12)
        for lev in np.arange(1800, 5400, 40):
            mk = (e2 > lev).astype(np.uint8)
            cs, _ = cv2.findContours(mk, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
            major = int(lev) % 200 == 0
            cv2.drawContours(top, cs, -1, (150, 200, 60) if major else (90, 120, 40), 2 if major else 1, cv2.LINE_AA)
        self.top = top; self.S = S
        a, b = self.p(86.72908, 27.68660), self.p(86.73370, 27.68896)
        self.rw = (np.array(a) * S, np.array(b) * S)
        self.c = (np.array(a) + np.array(b)) / 2 * S
    def frame(self, t):
        # tilted perspective camera, slow push and yaw
        s = 0.9 + 0.35 * ease(t / self.dur); yaw = math.radians(-25 + 20 * ease(t / self.dur))
        cx, cy = self.c
        src = np.float32([[cx - 330, cy - 330], [cx + 330, cy - 330], [cx + 330, cy + 330], [cx - 330, cy + 330]])
        R = np.array([[math.cos(yaw), -math.sin(yaw)], [math.sin(yaw), math.cos(yaw)]])
        src = np.float32([(R @ (q - [cx, cy])) + [cx, cy] for q in src])
        w1, w2 = 420 * s, 1100 * s
        dst = np.float32([[W / 2 - w1, 560], [W / 2 + w1, 560], [W / 2 + w2, 1600], [W / 2 - w2, 1600]])
        Mx = cv2.getPerspectiveTransform(src, dst)
        img = cv2.warpPerspective(self.top, Mx, (W, H), borderValue=(18, 16, 10))
        fade = np.clip((np.arange(H) - 450) / 400, 0, 1).astype(np.float32)[:, None, None]
        img = (img * fade + np.array([18, 16, 10], np.float32) * (1 - fade)).astype(np.uint8)
        k = ease((t - 1.0) / 1.6)
        a = cv2.perspectiveTransform(np.float32([[self.rw[0]]]), Mx)[0, 0]; b = cv2.perspectiveTransform(np.float32([[self.rw[1]]]), Mx)[0, 0]
        e = a + (b - a) * k
        glow = np.zeros((H // 2, W // 2, 3), np.uint8)
        if k > 0:
            cv2.line(img, tuple(np.int32(a * 4)), tuple(np.int32(e * 4)), (200, 255, 120), 8, cv2.LINE_AA, 2)
            cv2.line(glow, tuple(np.int32(a / 2)), tuple(np.int32(e / 2)), (120, 255, 80), 10, cv2.LINE_AA)
            for j in range(9):
                q = a + (b - a) * (j / 8)
                if j / 8 <= k: cv2.circle(img, tuple(np.int32(q * 4)), 7 * 4, (220, 255, 200), -1, cv2.LINE_AA, 2)
        img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 8), (W, H)))
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        TEAL = (60, 230, 170)
        d.text((60, 470), "LUKLA", font=font('Inter-ExtraBold.otf', 96), fill=TEAL)
        d.text((64, 580), "NEPAL · VNLK · 2 845 m", font=MONO, fill=(170, 220, 200))
        if t > 2.6:
            al = int(255 * clip((t - 2.6) / .5)); mid = (a + b) / 2
            for txt, dy in (("527 m", -150), ("11,7 %", 60)):
                tw = d.textlength(txt, font=fT)
                d.rectangle([mid[0] - tw / 2 - 16, mid[1] + dy, mid[0] + tw / 2 + 16, mid[1] + dy + 64], outline=TEAL + (al,), width=3, fill=(10, 20, 16, int(200 * al / 255)))
                d.text((mid[0] - tw / 2, mid[1] + dy + 6), txt, font=fT, fill=(230, 255, 245, al))
        chrome(d, t, "AVIATSIYA · RELYEF", "Nega bu yo'lakda samolyot tepaga qo'nadi?",
               [(1.2, 4.2, "Yo'lak bor-yo'g'i 527 metr."), (4.2, 7.0, "11,7 % qiyalik samolyotni tormozlaydi.")], accent=TEAL)
        d.text((60, H - 110), "Terrain: AWS Terrain Tiles · contours 40 m", font=fXS, fill=(255, 255, 255, 150))
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------- 5. Whiteboard: Fergana enclaves ----------------
class Whiteboard:
    dur = 8.0
    def __init__(self):
        cs = countries('ne/ne_10m_admin_0_countries.shp', ('UZB', 'KGZ', 'TJK'))
        lo0, lo1, la0, la1 = 69.4, 73.6, 39.6, 41.5
        def pr(lo, la): return ((lo - lo0) / (lo1 - lo0) * 960 + 60, (la1 - la) / (la1 - la0) * 520 * 1.3 + 640)
        self.pr = pr
        from shapely.geometry import box
        bb = box(lo0, la0, lo1, la1)
        self.strokes = []
        uz = [p for p in cs['UZB']]
        # border UZB/KGZ/TJK lines = boundaries clipped to box (draw each country's outline in box)
        for code in ('UZB', 'TJK'):
            for p in cs[code]:
                q = p.intersection(bb)
                if q.is_empty: continue
                qs = list(q.geoms) if q.geom_type == 'MultiPolygon' else [q]
                for g in qs:
                    if g.area < 0.003: continue
                    ln = g.exterior.difference(bb.exterior.buffer(0.02))
                    ls = list(ln.geoms) if ln.geom_type == 'MultiLineString' else [ln]
                    for l in ls:
                        if l.length > 0.05: self.strokes.append(np.array([pr(*c) for c in l.coords], np.float32))
        self.encl = [(71.09, 40.0, "So'x"), (71.73, 39.94, "Shohimardon"), (70.59, 39.83, "Vorux")]
        rng = np.random.default_rng(5)
        n = rng.normal(0, 3, (H, W)).astype(np.float32)
        base = np.full((H, W), 238, np.float32) - np.linspace(0, 14, W)[None, :] + cv2.GaussianBlur(n, (0, 0), 2)
        self.bg = cv2.merge([np.clip(base, 0, 255).astype(np.uint8)] * 3)
        tot = sum(len(s) for s in self.strokes); self.tot = tot
    def frame(self, t):
        img = self.bg.copy()
        k = ease((t - .8) / 3.0); budget = int(self.tot * k)
        tip = None
        for s in self.strokes:
            n = min(len(s), budget); budget -= n
            if n > 1:
                cv2.polylines(img, [np.int32(s[:n] * 4)], False, (60, 50, 45), 5 * 4 // 4 + 1, cv2.LINE_AA, 2)
                tip = s[n - 1]
            if budget <= 0: break
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        INK = (40, 40, 48); RED = (210, 40, 40); BLUE = (30, 80, 200)
        d.text((60, 470), "Farg'ona vodiysi", font=HAND, fill=BLUE)
        if t > 3.2:
            a = int(255 * clip((t - 3.2) / .4))
            for lo, la, tx in ((71.6, 40.75, "O'zbekiston"), (72.6, 40.0, "Qirg'iziston"), (69.95, 39.95, "Tojikiston")):
                x, y = self.pr(lo, la); tw = d.textlength(tx, font=HANDs)
                d.text((x - tw / 2, y - 40), tx, font=HANDs, fill=INK + (a,))
        for i, (lo, la, tx) in enumerate(self.encl):
            t0 = 4.2 + i * .7
            if t > t0:
                kk = clip((t - t0) / .5); x, y = self.pr(lo, la); r = 46
                d.arc([x - r, y - r * .8, x + r, y + r * .8], -90, -90 + 360 * kk, fill=RED, width=7)
                if kk >= 1:
                    d.text((x - 60 if i != 1 else x - 40, y + 40), tx, font=ImageFont.truetype('fonts/Caveat-Bold.ttf', 52), fill=RED)
        if tip is not None and k < 1:
            x, y = tip
            d.polygon([(x, y), (x + 14, y - 30), (x + 34, y - 20)], fill=(30, 30, 34))
            d.polygon([(x + 14, y - 30), (x + 34, y - 20), (x + 104, y - 160), (x + 84, y - 170)], fill=(40, 90, 210))
        chrome(d, t, "OQ DOSKA · ANKLAVLAR", "Nega vodiyda davlat ichida davlat bor?",
               [(1.0, 4.2, "Chegaralar sovet davrida chizilgan."), (4.2, 8.0, "Natijada — orolchadek anklavlar.")], accent=(210, 40, 40), dark=True)
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------------- 6. Lidar-like point cloud: Chimgan ----------------
class Lidar:
    dur = 7.0
    def __init__(self):
        e = dem('chimgan'); e = cv2.resize(e, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
        h, w = e.shape; yy, xx = np.mgrid[0:h, 0:w]
        step = 1
        self.X = (xx[::step, ::step].ravel() - w / 2) * 19.0   # metres approx (z13 px ~ 9.8 m *2)
        self.Y = (yy[::step, ::step].ravel() - h / 2) * 19.0
        self.Z = e[::step, ::step].ravel()
        self.N = len(self.Z)
        zmin, zmax = self.Z.min(), self.Z.max(); self.zn = (self.Z - zmin) / (zmax - zmin)
        lut = cv2.applyColorMap(np.arange(256, dtype=np.uint8)[:, None], cv2.COLORMAP_TURBO)[:, 0]
        self.col = lut[(self.zn * 255).astype(int)]
        i = np.argmax(self.Z); self.peak = (self.X[i], self.Y[i], self.Z[i])
        self.zmid = zmin
    def proj(self, X, Y, Z, yaw, pitch, dist):
        c, s = math.cos(yaw), math.sin(yaw)
        x = c * X - s * Y; y = s * X + c * Y
        z = (Z - self.zmid) * 1.6
        cp, sp = math.cos(pitch), math.sin(pitch)
        yc = y * cp - z * sp; zc = y * sp + z * cp
        depth = yc + dist
        f = 1100
        return W / 2 + f * x / depth, H / 2 + 200 - f * zc / depth, depth
    def frame(self, t):
        yaw = math.radians(20 + 40 * t / self.dur); pitch = math.radians(-58)
        u, v, dep = self.proj(self.X, self.Y, self.Z, yaw, pitch, 15500 - 2500 * ease(t / self.dur))
        img = np.zeros((H, W, 3), np.uint8); img[:] = (14, 12, 10)
        ok = (dep > 100) & (u > 0) & (u < W - 1) & (v > 0) & (v < H - 1)
        # scan reveal: points appear as a sweep line passes (in X)
        sweep = -10000 + 20000 * ease((t - .4) / 3.2)
        rot_x = math.cos(yaw) * self.X - math.sin(yaw) * self.Y
        ok &= rot_x < sweep
        o = np.argsort(-dep[ok]); ui = u[ok][o].astype(int); vi = v[ok][o].astype(int); cc = self.col[ok][o]
        img[vi, ui] = cc
        img = cv2.dilate(img, np.ones((2, 2), np.uint8))
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        d.text((60, 470), "CHIMYON", font=font('Inter-ExtraBold.otf', 96), fill=(255, 255, 255))
        d.text((64, 580), f"{ok.sum():,} NUQTA".replace(',', ' '), font=MONO, fill=(200, 200, 200))
        if t > 3.8:
            a = int(255 * clip((t - 3.8) / .5))
            pu, pv, _ = self.proj(np.array([self.peak[0]]), np.array([self.peak[1]]), np.array([self.peak[2]]), yaw, pitch, 15500 - 2500 * ease(t / self.dur))
            pu, pv = float(pu[0]), float(pv[0])
            d.line([pu, pv, pu, pv - 160], fill=(255, 255, 255, a), width=3)
            tx = "Katta Chimyon · ≈3 300 m"; tw = d.textlength(tx, font=fL)
            d.rounded_rectangle([pu - tw / 2 - 16, pv - 226, pu + tw / 2 + 16, pv - 164], 12, fill=(20, 20, 24, int(a * .85)), outline=ORANGE + (a,), width=3)
            d.text((pu - tw / 2, pv - 220), tx, font=fL, fill=(255, 255, 255, a))
        chrome(d, t, "LIDAR · REKONSTRUKSIYA", "Tog'ni nuqtalardan qursak qanday ko'rinadi?",
               [(1.0, 4.0, "Har bir nuqta — balandlik o'lchovi."), (4.0, 7.0, "Rang balandlikni bildiradi.")])
        d.text((60, H - 110), "Elevation: AWS Terrain Tiles (relyef modeli, haqiqiy lidar emas)", font=fXS, fill=(255, 255, 255, 150))
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

STY = {'aral': Aral, 'dark': DarkMap, 'globe': Globe, 'avia': Aviation, 'board': Whiteboard, 'lidar': Lidar}
if __name__ == '__main__':
    S = STY[sys.argv[2]]()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[3:]]
        ims = [cv2.resize(S.frame(t), (360, 640)) for t in ts]
        cv2.imwrite(f'st_{sys.argv[2]}.jpg', np.hstack(ims))
    else:
        n = int(S.dur * FPS)
        a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, n)
        for i in range(a, min(b, n)):
            sys.stdout.buffer.write(S.frame(i / FPS).tobytes())
