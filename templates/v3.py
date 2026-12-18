import sys, math; sys.path.insert(0, __import__('os').path.dirname(__file__))
import numpy as np, cv2, shapefile
from shapely.geometry import shape
from shapely.ops import nearest_points
from PIL import Image, ImageDraw, ImageFont
import v2_base as V
from v2_base import MapBase, ease, clip, W, H, FPS

INB = '/usr/share/fonts/opentype/inter/'
def IF(w, n): return ImageFont.truetype(INB + {'xb': 'Inter-ExtraBold.otf', 'b': 'Inter-Bold.otf'}[w], n)
TITLE, PILL, SUBF, CHIP, LBL = IF('xb', 62), IF('xb', 40), IF('b', 44), IF('b', 24), IF('b', 30)
CYAN, PURP, GOLD, WHITE = (80, 220, 255), (165, 120, 255), (255, 196, 70), (255, 255, 255)

def calm(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= .85
    im = cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR)
    return cv2.convertScaleAbs(im, alpha=.92, beta=-4)
class CalmMap(MapBase):
    def __init__(self, name):
        self.M = calm(cv2.imread(f'{name}.png')); self.z, self.X0, self.Y0 = map(int, open(f'{name}.geo').read().split())

def countries(path, codes):
    r = shapefile.Reader(path); fl = [f.name for f in r.fields[1:]]; out = {}
    for sr in r.iterShapeRecords():
        d = dict(zip(fl, sr.record))
        if d['ADM0_A3'] in codes:
            g = shape(sr.shape.__geo_interface__); out[d['ADM0_A3']] = (list(g.geoms) if g.geom_type == 'MultiPolygon' else [g], g)
    return out
C = countries('ne/ne_10m_admin_0_countries.shp', ('UZB', 'KAZ', 'KGZ', 'TJK', 'TKM', 'AFG', 'ESP', 'MAR', 'LIE'))

def title(d, parts, a=255, y=150):
    """parts: [(text, colour)]"""
    tw = sum(d.textlength(p, font=TITLE) for p, _ in parts); x = W / 2 - tw / 2
    for p, c in parts:
        d.text((x, y), p, font=TITLE, fill=c + (a,), stroke_width=3, stroke_fill=(0, 0, 0, a // 3)); x += d.textlength(p, font=TITLE)
def chip(d, txt, a=255, x=60, y=70):
    tw = d.textlength(txt, font=CHIP)
    d.rounded_rectangle([x, y, x + tw + 56, y + 44], 22, fill=(20, 30, 60, int(a * .8)), outline=(90, 130, 255, a), width=2)
    d.ellipse([x + 16, y + 15, x + 30, y + 29], outline=(140, 170, 255, a), width=3)
    d.text((x + 40, y + 8), txt, font=CHIP, fill=(170, 195, 255, a))
def pill(d, txt, cx, y, col, a=255, f=PILL, dark=True):
    tw = d.textlength(txt, font=f); h = f.size + 22
    d.rounded_rectangle([cx - tw / 2 - 20, y, cx + tw / 2 + 20, y + h], 14, fill=((20, 22, 30) if dark else col) + (int(a * .85),), outline=col + (a,), width=3)
    d.text((cx - tw / 2, y + 8), txt, font=f, fill=(col if dark else (20, 20, 24)) + (a,))
def sub(d, t, subs):
    for a0, a1, tx in subs:
        if not (a0 <= t < a1): continue
        n = int(len(tx) * clip((t - a0) / .6)); vis = tx[:n]
        words = tx.split(); lines, cur = [], ''
        for w in words:
            tt = (cur + ' ' + w).strip()
            if d.textlength(tt, font=SUBF) > W - 180 and cur: lines.append(cur); cur = w
            else: cur = tt
        lines.append(cur); c = 0; y = 1600 - 30 * (len(lines) - 1)
        for ln in lines:
            v = ln[:max(0, n - c)]; c += len(ln) + 1
            lw = d.textlength(ln, font=SUBF); x = W / 2 - lw / 2
            d.text((x, y), ln, font=SUBF, fill=(150, 155, 170), stroke_width=3, stroke_fill=(0, 0, 0, 140))
            d.text((x, y), v, font=SUBF, fill=WHITE, stroke_width=3, stroke_fill=(0, 0, 0, 160)); y += 60
    d.text((W - 190, H - 90), "@xu11as", font=CHIP, fill=(255, 255, 255, 190))
def credit(d): d.text((60, H - 90), "Imagery: Sentinel-2 cloudless © EOX · Natural Earth", font=IF('b', 18), fill=(255, 255, 255, 130))
def frame_end(img, d_fn):
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA'); d_fn(d)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
def label(d, x, y, txt, a=255, col=WHITE, f=LBL):
    tw = d.textlength(txt, font=f); d.text((x - tw / 2, y - f.size / 2), txt, font=f, fill=col + (a,), stroke_width=3, stroke_fill=(0, 0, 0, int(a * .6)))

# 1. sequential colour-in with counter
class S1(CalmMap):
    dur = 7.0
    def __init__(self): super().__init__('casia')
    def frame(self, t):
        c = self.px(66, 41); cx, cy, s = self.cam(t, [(0, *c, .78), (7, *c, .84)])
        img = self.base(cx, cy, s)
        img = self.region(img, C['UZB'][0], (240, 240, 240), ease((t - .2) / .5), .25)
        seq = [('KAZ', (90, 170, 245), "Qozog'iston", (67, 48)), ('KGZ', (80, 200, 120), "Qirg'iziston", (74.5, 41.5)), ('TJK', (200, 120, 230), 'Tojikiston', (71, 38.6)), ('AFG', (90, 220, 230), "Afg'oniston", (66, 34)), ('TKM', (120, 140, 250), 'Turkmaniston', (59, 39))]
        n = 0
        for i, (code, col, _, _) in enumerate(seq):
            k = ease((t - .9 - i * .8) / .5)
            if k > 0: n = i + 1
            img = self.region(img, C[code][0], col, k, .5, (255, 255, 255))
        img = self.finish(img)
        def dr(d):
            chip(d, "SATELLITE"); title(d, [("O'zbekiston", CYAN), (" qo'shnilari", WHITE)])
            if n: pill(d, f"{n} / 5 davlat", W / 2, 240, GOLD, 255, IF('xb', 34))
            for i, (code, col, nm, (lo, la)) in enumerate(seq):
                a = int(255 * clip((t - 1.1 - i * .8) / .4))
                if a: x, y = self.sc(lo, la); label(d, x, y, nm, a)
            sub(d, t, [(0.3, 3.6, "O'zbekiston beshta davlat bilan chegaradosh."), (3.6, 7.0, "Ularning hech biri dengizga chiqmaydi.")]); credit(d)
        return frame_end(img, dr)

# 2. size comparison with stat pills and question mark
class S2(CalmMap):
    dur = 7.0
    def __init__(self): super().__init__('casia')
    def frame(self, t):
        c = self.px(66.5, 45); cx, cy, s = self.cam(t, [(0, *c, .66), (7, *c, .7)])
        img = self.base(cx, cy, s)
        img = self.region(img, C['KAZ'][0], (60, 150, 245), ease((t - .2) / .6), .5, (120, 200, 255))
        u = ease((t - 1.0) / 1.6); src, dst = (64.6, 41.4), (67.5, 48.0)
        lat = src[1] + (dst[1] - src[1]) * u; lon = src[0] + (dst[0] - src[0]) * u
        sc = math.cos(math.radians(src[1])) / math.cos(math.radians(lat)); P0, P = self.px(*src), self.px(lon, lat)
        lay = img.copy(); g = np.zeros((H // 2, W // 2, 3), np.uint8)
        for p in C['UZB'][0]:
            pts = (np.array([self.px(*q) for q in p.exterior.coords]) - P0) * sc + P
            r = np.float32(pts * self.s + [W / 2 - self.cx * self.s, H / 2 - self.cy * self.s])
            cv2.fillPoly(lay, [np.int32(r * 4)], (230, 110, 150), cv2.LINE_AA, 2); cv2.polylines(g, [np.int32(r / 2)], True, (255, 190, 220), 3, cv2.LINE_AA)
        img = cv2.addWeighted(img, .25, lay, .75, 0); img = cv2.add(img, cv2.resize(cv2.GaussianBlur(g, (0, 0), 3), (W, H)))
        img = self.finish(img)
        def dr(d):
            title(d, [("Qozog'iston", GOLD), (" vs ", (150, 160, 190)), ("O'zbekiston", PURP)])
            if t > 2.6:
                a = int(255 * clip((t - 2.6) / .4))
                pill(d, "~6× katta", W / 2, 240, GOLD, a, IF('xb', 34))
            if t > 4.0:
                a = int(255 * clip((t - 4.0) / .4))
                pill(d, "20,5M", W / 2 - 130, 330, GOLD, a); pill(d, "38,1M", W / 2 + 130, 330, PURP, a)
                d.text((W / 2 - 130 - d.textlength("AHOLI", font=CHIP) / 2, 410), "AHOLI", font=CHIP, fill=(200, 200, 210, a)); d.text((W / 2 + 130 - d.textlength("AHOLI", font=CHIP) / 2, 410), "AHOLI", font=CHIP, fill=(200, 200, 210, a))
            if 4.8 < t:
                a = int(255 * clip((t - 4.8) / .3)); x, y = self.sc(76, 47.5)
                d.text((x - 40, y - 80), "?", font=IF('xb', 160), fill=(255, 255, 255, a), stroke_width=4, stroke_fill=(0, 0, 0, a // 2))
            sub(d, t, [(0.3, 3.8, "Qozog'iston O'zbekistondan 6 barobar katta."), (3.8, 7.0, "Lekin aholisi deyarli 2 barobar kam.")]); credit(d)
            d.text((60, H - 120), "Aholi: stat.uz (2025), stat.gov.kz", font=IF('b', 18), fill=(255, 255, 255, 130))
        return frame_end(img, dr)

# 3. city triangle
class S3(CalmMap):
    dur = 7.0
    def __init__(self): super().__init__('uzb')
    def frame(self, t):
        c = self.px(69.7, 40.6); cx, cy, s = self.cam(t, [(0, *self.px(64, 41.3), .38), (2.2, *c, .62), (7, *c, .66)])
        img = self.base(cx, cy, s)
        img = self.region(img, C['UZB'][0], (60, 150, 245), ease((t - .2) / .6), .38, (120, 200, 255))
        img = self.finish(img)
        cities = [("Toshkent", 69.24, 41.31), ("Andijon", 72.34, 40.78), ("Samarqand", 66.96, 39.65)]
        P = [np.array(self.sc(lo, la)) for _, lo, la in cities]
        g = np.zeros((H // 2, W // 2, 3), np.uint8); lay = img.copy()
        k = ease((t - 2.4) / 1.6)
        if k >= 1: cv2.fillPoly(lay, [np.int32(np.array(P) * 4)], (70, 190, 255), cv2.LINE_AA, 2); img = cv2.addWeighted(img, .75, lay, .25, 0)
        for i in range(3):
            kk = clip(k * 3 - i)
            if kk <= 0: continue
            a, b = P[i], P[(i + 1) % 3]; e = a + (b - a) * kk
            cv2.line(img, tuple(np.int32(a * 4)), tuple(np.int32(e * 4)), (70, 196, 255), 6, cv2.LINE_AA, 2)
            cv2.line(g, tuple(np.int32(a / 2)), tuple(np.int32(e / 2)), (70, 196, 255), 6, cv2.LINE_AA)
        img = cv2.add(img, cv2.resize(cv2.GaussianBlur(g, (0, 0), 5), (W, H)))
        def dr(d):
            title(d, [("Aholi ", WHITE), ("qayerda", GOLD), ("?", WHITE)])
            if t > 4.4: pill(d, "38 mln kishi", W / 2, 240, GOLD, int(255 * clip((t - 4.4) / .4)), IF('xb', 34))
            for (nm, lo, la), p in zip(cities, P):
                a = int(255 * clip((t - 2.2) / .4))
                if a:
                    d.ellipse([p[0] - 11, p[1] - 11, p[0] + 11, p[1] + 11], fill=WHITE + (a,), outline=GOLD + (a,), width=4)
                    label(d, p[0], p[1] - 42, nm, a)
            sub(d, t, [(0.3, 3.6, "38 million kishining ko'pi qayerda yashaydi?"), (3.6, 7.0, "Sharqda: Toshkent, Samarqand va vodiy oralig'ida.")]); credit(d)
        return frame_end(img, dr)

# 4. flowing river
def river():
    r = shapefile.Reader('riv/ne_10m_rivers_lake_centerlines.shp'); fl = [f.name for f in r.fields[1:]]; segs = {}
    for sr in r.iterShapeRecords():
        d = dict(zip(fl, sr.record)); nm = d.get('name')
        if nm in ('Panj', 'Amu Darya') and len(sr.shape.points) > 100: segs[nm] = np.array(sr.shape.points)
    pj, am = segs['Panj'], segs['Amu Darya']
    if pj[0, 0] < pj[-1, 0]: pj = pj[::-1]
    if am[0, 1] > am[-1, 1]: am = am[::-1]
    return np.vstack([pj, am])
class S4(CalmMap):
    dur = 7.0
    def __init__(self): super().__init__('uzb'); self.R = river()
    def frame(self, t):
        c = self.px(64.5, 40.8); cx, cy, s = self.cam(t, [(0, *self.px(68, 38.5), .5), (7, *c, .4)])
        img = self.base(cx, cy, s); img = cv2.convertScaleAbs(img, alpha=.85); img = self.finish(img)
        p = np.array([self.sc(lo, la) for lo, la in self.R], np.float32)
        seg = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)]); L = seg[-1] * ease((t - .4) / 4.0)
        n = np.searchsorted(seg, L); pts = p[:max(2, n)]
        g = np.zeros((H // 2, W // 2, 3), np.uint8)
        cv2.polylines(img, [np.int32(pts * 4)], False, (255, 220, 120), 5, cv2.LINE_AA, 2)
        cv2.polylines(g, [np.int32(pts / 2)], False, (255, 200, 90), 7, cv2.LINE_AA)
        # moving flow particles
        for j in range(26):
            q = ((t * .12 + j / 26) % 1) * L
            i = min(np.searchsorted(seg, q), len(p) - 1)
            if seg[i] <= L: cv2.circle(img, tuple(np.int32(p[i] * 4)), 7 * 4, (255, 255, 235), -1, cv2.LINE_AA, 2)
        img = cv2.add(img, cv2.resize(cv2.GaussianBlur(g, (0, 0), 6), (W, H)))
        def dr(d):
            chip(d, "SATELLITE"); title(d, [("Daryo ", WHITE), ("xaritada", CYAN)])
            a = int(255 * clip((t - 4.4) / .4))
            if a:
                x, y = self.sc(59.5, 44.8); label(d, x, y, "OROL", a)
            a = int(255 * clip((t - .6) / .4)); x, y = self.sc(71.5, 37.2); label(d, x, y, "Pomir", a)
            a = int(255 * clip((t - 2.2) / .4)); x, y = self.sc(62.5, 41.3); label(d, x, y, "Amudaryo", a, CYAN, IF('xb', 40))
            sub(d, t, [(0.3, 3.6, "Amudaryo Pomir tog'laridan boshlanadi"), (3.6, 7.0, "va Orol tomon oqadi.")]); credit(d)
        return frame_end(img, dr)

# 5. textured globe
class S5:
    dur = 7.0
    def __init__(self):
        self.T = calm(cv2.imread('world.png')); self.Th, self.Tw = self.T.shape[:2]
        self.r = 470; yy, xx = np.mgrid[0:2 * self.r, 0:2 * self.r].astype(np.float32)
        self.x = (xx - self.r + .5) / self.r; self.y = -(yy - self.r + .5) / self.r
        self.mask = (self.x ** 2 + self.y ** 2) <= 1; self.zz = np.sqrt(np.clip(1 - self.x ** 2 - self.y ** 2, 0, 1))
        self.uzb = C['UZB'][0]; self.lie = C['LIE'][0]
    def frame(self, t):
        u = ease(t / 5.0); lon0 = 10 + (64 - 10) * u; lat0 = 47 + (40 - 47) * u
        la0, lo0 = math.radians(lat0), math.radians(lon0)
        X, Y, Z = self.x, self.y, self.zz
        lat = np.arcsin(np.clip(Y * math.cos(la0) + Z * math.sin(la0), -1, 1))
        lon = lo0 + np.arctan2(X, Z * math.cos(la0) - Y * math.sin(la0))
        lon = (lon + math.pi) % (2 * math.pi) - math.pi
        mx = (lon / (2 * math.pi) + .5) * self.Tw
        latc = np.clip(lat, -1.47, 1.47); my = (1 - np.log(np.tan(latc) + 1 / np.cos(latc)) / math.pi) / 2 * self.Th
        g = cv2.remap(self.T, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR)
        shade = (0.35 + 0.65 * self.zz)[..., None]; g = (g * shade).astype(np.uint8)
        img = np.zeros((H, W, 3), np.uint8); img[:] = (40, 22, 14)
        glow = np.zeros((H, W, 3), np.uint8); cxp, cyp = W // 2, H // 2 + 40
        cv2.circle(glow, (cxp, cyp), self.r + 25, (180, 110, 50), -1, cv2.LINE_AA); img = cv2.add(img, cv2.GaussianBlur(glow, (0, 0), 30))
        y0, x0 = cyp - self.r, cxp - self.r; roi = img[y0:y0 + 2 * self.r, x0:x0 + 2 * self.r]; roi[self.mask] = g[self.mask]
        def proj(lo, la):
            lo, la = math.radians(lo), math.radians(la)
            zc = math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo - lo0)
            xx = math.cos(la) * math.sin(lo - lo0); yy = math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo - lo0)
            return cxp + xx * self.r, cyp - yy * self.r, zc
        k = ease((t - 4.4) / .6); lay = img.copy()
        for ps, col in ((self.uzb, (240, 120, 160)), (self.lie, (240, 120, 160))):
            for p in ps:
                q = [proj(*c) for c in p.exterior.coords]
                if min(z for _, _, z in q) < 0: continue
                pts = np.array([(a, b) for a, b, _ in q], np.float32)
                cv2.fillPoly(lay, [np.int32(pts * 4)], col, cv2.LINE_AA, 2); cv2.polylines(img, [np.int32(pts * 4)], True, (255, 255, 255), 2, cv2.LINE_AA, 2)
        img = cv2.addWeighted(img, 1 - .6 * k, lay, .6 * k, 0) if k > 0 else img
        def dr(d):
            title(d, [("Butun ", WHITE), ("sayyora", CYAN)])
            if k > 0:
                for (lo, la, nm) in ((9.55, 47.15, "Lixtenshteyn"), (64.5, 41.5, "O'zbekiston")):
                    x, y, z = proj(lo, la)
                    if z > 0: d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=GOLD + (int(255 * k),)); label(d, x, y - 40, nm, int(255 * k))
            sub(d, t, [(0.3, 4.2, "Dunyoda ikki karra dengizga chiqmaydigan"), (4.2, 7.0, "faqat ikkita davlat bor.")]); credit(d)
        return frame_end(img, dr)

# 6. ships + distance
class S6(CalmMap):
    dur = 7.0
    def __init__(self):
        super().__init__('gib')
        e = max(C['ESP'][0], key=lambda p: p.area); m = C['MAR'][1]
        from shapely.geometry import box
        bb = box(-6.2, 35.6, -5.2, 36.3)
        a, b = nearest_points(e.intersection(bb), m.intersection(bb)); self.A, self.B = (a.x, a.y), (b.x, b.y)
        self.km = math.hypot((a.x - b.x) * 111.32 * math.cos(math.radians(36)), (a.y - b.y) * 110.6)
    def frame(self, t):
        c = self.px(-5.6, 35.95); cx, cy, s = self.cam(t, [(0, *c, .95), (7, *c, 1.05)])
        img = self.base(cx, cy, s)
        img = self.region(img, C['ESP'][0], (70, 70, 230), ease((t - .3) / .5), .16); img = self.region(img, C['MAR'][0], (60, 190, 120), ease((t - .6) / .5), .16)
        img = self.finish(img)
        def dr(d):
            title(d, [("Yevropa", CYAN), (" & ", WHITE), ("Afrika", GOLD)])
            for j, (y0, dirn) in enumerate(((35.98, 1), (35.93, -1))):
                for kq in range(2):
                    q = ((t * .09 + kq * .5 + j * .25) % 1.2) - .1
                    lo = -6.1 + q * 1.4 if dirn > 0 else -4.7 - q * 1.4
                    x, y = self.sc(lo, y0); V.ship(d, x, y, dirn, .8)
            if t > 2.2:
                a = int(255 * clip((t - 2.2) / .4)); k = ease((t - 2.2) / .8)
                P, Q = np.array(self.sc(*self.A)), np.array(self.sc(*self.B)); E = P + (Q - P) * k
                d.line([tuple(P), tuple(E)], fill=WHITE + (a,), width=5)
                for p in (P, E): d.ellipse([p[0] - 10, p[1] - 10, p[0] + 10, p[1] + 10], fill=GOLD + (a,))
                if k >= 1: pill(d, f"≈ {self.km:.0f} km", (P[0] + Q[0]) / 2 + 150, (P[1] + Q[1]) / 2 - 30, GOLD, a, IF('xb', 34), dark=False)
            a = int(255 * clip((t - .8) / .4)); x, y = self.sc(-5.9, 36.4); label(d, x, y, "ISPANIYA", a); x, y = self.sc(-5.5, 35.5); label(d, x, y, "MAROKASH", a)
            sub(d, t, [(0.3, 3.6, "Gibraltar bo'g'ozi: Yevropa va Afrika orasida"), (3.6, 7.0, f"eng tor joyi atigi {self.km:.0f} kilometr.")]); credit(d)
        return frame_end(img, dr)

STY = {'s1': S1, 's2': S2, 's3': S3, 's4': S4, 's5': S5, 's6': S6}
if __name__ == '__main__':
    S = STY[sys.argv[2]]()
    if sys.argv[1] == 'stills':
        cv2.imwrite(f'st_{sys.argv[2]}.jpg', np.hstack([cv2.resize(S.frame(float(x)), (360, 640)) for x in sys.argv[3:]]))
    else:
        for i in range(int(S.dur * FPS)): sys.stdout.buffer.write(S.frame(i / FPS).tobytes())
