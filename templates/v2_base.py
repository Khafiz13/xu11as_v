import math, sys, re, cv2, numpy as np, shapefile
from shapely.geometry import shape
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
FT = 'fonts/'
def F(n, s): return ImageFont.truetype(FT + n, s)
SUB = F('Poppins-Bold.ttf', 50)
SERIF = F('Tinos-Bold.ttf', 50)
SERIF_BIG = F('Tinos.ttf', 110)
CAP = F('Poppins-SemiBold.ttf', 34)
NUM = F('Poppins-ExtraBold.ttf', 120)
MID = F('Poppins-ExtraBold.ttf', 64)
SMALL = F('Poppins-Bold.ttf', 28)
YEL = (255, 210, 63)
IN = lambda n: ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', n)
RED = (235, 64, 52)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))

def polys(path, codes, key='ADM0_A3'):
    r = shapefile.Reader(path); fl = [f.name for f in r.fields[1:]]; out = {}
    for sr in r.iterShapeRecords():
        d = dict(zip(fl, sr.record)); k = d.get(key)
        if k in codes:
            g = shape(sr.shape.__geo_interface__)
            out[k] = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
    return out
C = polys('ne50/ne_50m_admin_0_countries.shp', ('CHN', 'IND', 'JPN', 'KOR', 'SAU', 'ARE', 'IRN', 'OMN'))
MAR = polys('mar/ne_10m_geography_marine_polys.shp', ('Persian Gulf',), key='name')

def subtitle(d, t, subs, ybase=1470):
    """centered subtitle, *word* = yellow; typed letter by letter"""
    for a0, a1, tx in subs:
        if not (a0 <= t < a1): continue
        toks = re.findall(r'\*[^*]+\*|[^*\s]+', tx)
        words = []
        for tk in toks:
            if tk.startswith('*'): words += [(w, True) for w in tk.strip('*').split()]
            elif re.fullmatch(r'[.,:;!?]+', tk) and words: words[-1] = (words[-1][0] + tk, words[-1][1])
            else: words.append((tk, False))
        # wrap
        lines, cur, cw = [], [], 0; sp = d.textlength(' ', font=SUB)
        for w, hl in words:
            wl = d.textlength(w, font=SUB)
            if cur and cw + sp + wl > W - 140: lines.append(cur); cur, cw = [], 0
            cur.append((w, hl)); cw += (sp if cw else 0) + wl
        lines.append(cur)
        total = sum(len(w) + 1 for w, _ in words); n = int(total * clip((t - a0) / .55)); c = 0
        y = ybase - (len(lines) - 1) * 34
        for ln in lines:
            lw = sum(d.textlength(w, font=SUB) for w, _ in ln) + sp * (len(ln) - 1); x = W / 2 - lw / 2
            for w, hl in ln:
                vis = w[:max(0, n - c)]; c += len(w) + 1
                if vis: d.text((x, y), vis, font=SUB, fill=YEL if hl else (255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0, 150))
                x += d.textlength(w, font=SUB) + sp
            y += 68
    d.text((W - 200, H - 100), "@xu11as", font=SMALL, fill=(255, 255, 255, 200))

def vivid(im):
    hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255)
    im = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    return cv2.convertScaleAbs(im, alpha=1.12, beta=-6)

class MapBase:
    def __init__(self, name):
        self.M = vivid(cv2.imread(f'{name}.png'))
        self.z, self.X0, self.Y0 = map(int, open(f'{name}.geo').read().split())
    def px(self, lon, lat):
        x = (lon + 180) / 360 * 2**self.z; r = math.radians(lat)
        y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2**self.z
        return np.array(((x - self.X0) * 256, (y - self.Y0) * 256))
    def cam(self, t, keys):
        for a, b in zip(keys, keys[1:]):
            if t <= b[0]:
                u = ease((t - a[0]) / (b[0] - a[0])); return [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3)]
        return list(keys[-1][1:])
    def base(self, cx, cy, s):
        mh, mw = self.M.shape[:2]
        s = max(s, H / mh * 1.001, W / mw * 1.001)
        cx = min(max(cx, W / 2 / s), mw - W / 2 / s); cy = min(max(cy, H / 2 / s), mh - H / 2 / s)
        self.cx, self.cy, self.s = cx, cy, s
        A = np.float32([[s, 0, W / 2 - cx * s], [0, s, H / 2 - cy * s]])
        return cv2.warpAffine(self.M, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    def sc(self, lon, lat):
        p = self.px(lon, lat); return (p[0] * self.s + W / 2 - self.cx * self.s, p[1] * self.s + H / 2 - self.cy * self.s)
    def ring(self, p): return np.array([self.sc(*c) for c in p.exterior.coords], np.float32)
    def region(self, img, ps, col, k, fill=.45, glow=None):
        if k <= 0: return img
        layer = img.copy(); rings = [self.ring(p) for p in ps]
        cv2.fillPoly(layer, [np.int32(r * 4) for r in rings], col, cv2.LINE_AA, 2)
        img = cv2.addWeighted(img, 1 - fill * k, layer, fill * k, 0)
        g = np.zeros((H // 4, W // 4, 3), np.uint8)
        for r in rings:
            cv2.polylines(img, [np.int32(r * 4)], True, tuple(int(v * k + 0) for v in (glow or (255, 255, 255))), 3, cv2.LINE_AA, 2)
            cv2.polylines(g, [np.int32(r / 4)], True, tuple(int(v * k * .6) for v in (glow or (255, 255, 255))), 2, cv2.LINE_AA)
        return cv2.add(img, cv2.resize(cv2.GaussianBlur(g, (0, 0), 3), (W, H)))
    def finish(self, img):
        v = getattr(self, '_vig', None)
        if v is None:
            yy, xx = np.mgrid[0:H, 0:W]
            self._vig = v = cv2.merge([(1 - .4 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H / 2) / (H * .75)) ** 2, 0, 1)).astype(np.float32)] * 3)
            self._bot = (1 - .45 * np.clip((np.arange(H) - 1250) / 400, 0, 1)).astype(np.float32)[:, None, None]
        return np.clip(img.astype(np.float32) * v * self._bot, 0, 255).astype(np.uint8)

def serif_label(d, x, y, txt, a=255, f=SERIF):
    tw = d.textlength(txt, font=f)
    d.text((x - tw / 2, y - f.size / 2), txt, font=f, fill=(255, 255, 255, a), stroke_width=3, stroke_fill=(0, 0, 0, int(a * .5)))
def dot(d, x, y, t, a=1.0, r=22):
    for k in range(2):
        rr = r + ((t * 1.1 + k * .5) % 1) * 60
        d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=RED + (int(220 * (1 - (rr - r) / 60) * a),), width=5)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 90, 50, int(255 * a)))

# ---------- 1. map + region overlay + serif labels ----------
class S1(MapBase):
    dur = 5.5
    def __init__(self): super().__init__('gulf')
    def frame(self, t):
        A, B = self.px(51.5, 27.5), self.px(56.2, 26.3)
        cx, cy, s = self.cam(t, [(0, *A, .42), (1.5, *A, .46), (4.2, *B, .95), (5.5, *B, 1.0)])
        img = self.base(cx, cy, s)
        img = self.region(img, MAR['Persian Gulf'], (250, 205, 150), ease((t - .3) / .9), .32, (255, 235, 210))
        img = self.finish(img)
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        a1 = int(255 * clip((t - .7) / .5) * clip((3.6 - t) / .4))
        if a1 > 0: x, y = self.sc(51.3, 27.4); serif_label(d, x, y, "FORS KO'RFAZI", a1)
        if t > 3.0:
            a = clip((t - 3.0) / .4); x, y = self.sc(56.35, 26.55); dot(d, x, y, t, a)
            serif_label(d, x - 40, y - 120, "HORMUZ BO'G'OZI", int(255 * a))
            x2, y2 = self.sc(57.3, 27.6); serif_label(d, x2, y2, "ERON", int(255 * a), F('Tinos-Bold.ttf', 44))
        subtitle(d, t, [(0, 2.7, "Nega dunyo nefti *bitta bo'g'ozga* bog'liq?"), (2.7, 5.5, "Bu — *Hormuz bo'g'ozi.*")])
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------- 2. split screen lanes ----------
def ship(d, x, y, dirn, sc=1.0, a=255):
    L, Wd = 70 * sc, 14 * sc
    pts = [(x - L / 2 * dirn, y - Wd / 2), (x + L / 2 * dirn - 12 * dirn * sc, y - Wd / 2), (x + L / 2 * dirn, y), (x + L / 2 * dirn - 12 * dirn * sc, y + Wd / 2), (x - L / 2 * dirn, y + Wd / 2)]
    for k in range(1, 6):
        d.line([(x - L / 2 * dirn - k * 22 * dirn, y - k * 3), (x - L / 2 * dirn - k * 22 * dirn - 18 * dirn, y - k * 3)], fill=(255, 255, 255, int(a * (1 - k / 6))), width=3)
        d.line([(x - L / 2 * dirn - k * 22 * dirn, y + k * 3), (x - L / 2 * dirn - k * 22 * dirn - 18 * dirn, y + k * 3)], fill=(255, 255, 255, int(a * (1 - k / 6))), width=3)
    d.polygon(pts, fill=(245, 245, 240, a), outline=(40, 40, 40, a))
class S2(MapBase):
    dur = 5.5
    def __init__(self): super().__init__('strait')
    def frame(self, t):
        out = np.zeros((H, W, 3), np.uint8)
        panels = [((56.15, 26.72), 0, 930, 1, "KIRISH → KO'RFAZ", YEL), ((56.45, 26.22), 990, 1920, -1, "CHIQISH ← OKEAN", (255, 255, 255))]
        for (lo, la), y0, y1, dirn, lab, col in panels:
            c = self.px(lo, la); s = 1.1 + .1 * ease(t / self.dur)
            A = np.float32([[s, 0, W / 2 - c[0] * s], [0, s, (y1 - y0) / 2 - c[1] * s]])
            out[y0:y1] = cv2.warpAffine(self.M, A, (W, y1 - y0), borderMode=cv2.BORDER_REFLECT)
        out = cv2.convertScaleAbs(out, alpha=1.05)
        im = Image.fromarray(cv2.cvtColor(out, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        d.rectangle([0, 930, W, 990], fill=(10, 12, 16))
        for i, ((lo, la), y0, y1, dirn, lab, col) in enumerate(panels):
            k = ease((t - .4 - i * .5) / .8); yc = (y0 + y1) / 2
            if k <= 0: continue
            x0, x1 = (0, W * k) if dirn > 0 else (W * (1 - k), W)
            for dy in (-70, 70): d.line([x0, yc + dy, x1, yc + dy], fill=col + (255,), width=6)
            d.text((60, yc - 40), "≈3 km", font=IN(30), fill=(255, 255, 255, int(255 * k)))
            tw = d.textlength(lab, font=IN(28))
            d.rounded_rectangle([W - tw - 100, y0 + 60, W - 50, y0 + 112], 10, fill=col + (int(235 * k),))
            d.text((W - tw - 75, y0 + 66), lab, font=IN(28), fill=(20, 20, 24, int(255 * k)))
            if t > 1.4 + i * .4:
                u = ((t - 1.4 - i * .4) / 4.0)
                for j in range(2):
                    p = (u + j * .5) % 1.3 - .15
                    x = p * W if dirn > 0 else W - p * W
                    ship(d, x, yc, dirn, 1.3)
        subtitle(d, t, [(0.4, 2.9, "Tankerlar *ikki yo'lakdan* yuradi:"), (2.9, 5.5, "biri *kiradi*, biri *chiqadi*.")], 1700)
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------- cards ----------
def blue_bg():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([216, 100, 30], np.float32), np.array([190, 70, 24], np.float32)
    bg = (top * (1 - y[..., None]) + bot * y[..., None]) * np.ones((H, W, 1), np.float32)
    bg = bg.astype(np.uint8)
    for gx in range(0, W, 54): cv2.line(bg, (gx, 0), (gx, H), (230, 120, 50), 1)
    for gy in range(0, H, 54): cv2.line(bg, (0, gy), (W, gy), (230, 120, 50), 1)
    return cv2.addWeighted(bg, .85, cv2.GaussianBlur(bg, (0, 0), 1), .15, 0)
BG = None
def ship_icon(d, x, y, col):
    d.polygon([(x - 34, y), (x + 34, y), (x + 24, y + 18), (x - 24, y + 18)], fill=col)
    d.rectangle([x - 6, y - 26, x + 10, y], fill=col); d.rectangle([x - 22, y - 12, x + 22, y - 2], fill=col)
class S3:
    dur = 5.5
    def frame(self, t):
        global BG
        if BG is None: BG = blue_bg()
        im = Image.fromarray(cv2.cvtColor(BG, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        def ctext(y, s, f, col, a=255):
            tw = d.textlength(s, font=f); d.text((W / 2 - tw / 2, y), s, font=f, fill=col + (a,))
        a0 = int(255 * clip(t / .4))
        ctext(560, "HAR KUNI HORMUZ ORQALI", CAP, (255, 255, 255), a0)
        v = int(20_000_000 * ease((t - .3) / 1.8) ** .6)
        ctext(620, f"{v:,}".replace(',', ' '), NUM, YEL, a0)
        ctext(780, "BARREL NEFT", CAP, YEL, a0)
        if t > 2.4:
            k = clip((t - 2.4) / .6)
            for i in range(5):
                x = W / 2 + (i - 2) * 120; y = 960
                if i == 0:
                    d.ellipse([x - 52, y - 46, x + 52, y + 58], outline=YEL + (int(255 * k),), width=5)
                    ship_icon(d, x, y, YEL + (int(255 * k),))
                else: ship_icon(d, x, y, (140, 180, 240, int(200 * k)))
            ctext(1080, "≈ 5 tadan 1", IN(64), (255, 255, 255), int(255 * k))
            ctext(1170, "dunyo iste'molining", CAP, (220, 230, 255), int(255 * k))
        subtitle(d, t, [(0.3, 2.6, "Har kuni *20 million barrel* neft,"), (2.6, 5.5, "dunyo iste'molining *beshdan biri*.")])
        d.text((60, H - 100), "Manba: EIA, 2024", font=SMALL, fill=(255, 255, 255, 170))
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

class S6:
    dur = 5.5
    def frame(self, t):
        global BG
        if BG is None: BG = blue_bg()
        im = Image.fromarray(cv2.cvtColor(BG, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        tw = d.textlength("MLN BARREL / KUN", font=CAP); d.text((W / 2 - tw / 2, 520), "MLN BARREL / KUN", font=CAP, fill=(255, 255, 255))
        base_y, maxh = 1280, 620
        for i, (val, lab, col, t0) in enumerate([(20.0, "HORMUZ", YEL, .3), (2.6, "BO'SH QUVUR\nQUVVATI", (255, 150, 50), 1.4)]):
            k = ease((t - t0) / 1.0)
            if k <= 0: continue
            x = W / 2 - 230 + i * 300; h = maxh * val / 20 * k
            d.rectangle([x, base_y - h, x + 200, base_y], fill=col + (255,))
            s = f"{val * k:.1f}M".replace('.', ',') if val < 10 else f"{val * k:.0f}M"
            d.text((x + 100 - d.textlength(s, font=MID) / 2, base_y - h - 84), s, font=MID, fill=(255, 255, 255))
            for j, ln in enumerate(lab.split('\n')):
                d.text((x + 100 - d.textlength(ln, font=SMALL) / 2, base_y + 16 + j * 34), ln, font=SMALL, fill=(255, 255, 255))
        if t > 3.0:
            a = int(255 * clip((t - 3.0) / .4)); s = "≈ 8 barobar kam"
            d.rounded_rectangle([W / 2 - 240, 1360, W / 2 + 240, 1440], 18, fill=(255, 255, 255, a))
            d.text((W / 2 - d.textlength(s, font=IN(36)) / 2, 1376), s, font=IN(36), fill=(30, 60, 160, a))
        subtitle(d, t, [(0.3, 2.8, "Aylanma quvurlarda bo'sh joy — *2,6 million*,"), (2.8, 5.5, "bo'g'ozdagidan *qariyb 8 barobar* kam.")], 1620)
        d.text((60, H - 100), "Manba: EIA, 2024", font=SMALL, fill=(255, 255, 255, 170))
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------- 4. routes to Asia ----------
class S4(MapBase):
    dur = 6.0
    def __init__(self):
        super().__init__('asia')
        H0 = (56.4, 26.4)
        main = [H0, (58.8, 23.2), (62, 20), (72, 8), (80.5, 5.5), (95, 6), (100.5, 3), (104, 1.3), (110, 8), (117, 18), (121.5, 25), (122.5, 30.5)]
        self.routes = [main, main[:9] + [(119, 22), (124, 30), (127, 33.2), (129.1, 35.1)], main[:9] + [(119, 22), (124, 29), (130, 31.5), (135.2, 33.6)], [H0, (58.8, 23.2), (62, 20.5), (66, 21.5), (69.6, 22.4)]]
    def frame(self, t):
        A, B = self.px(80, 22), self.px(100, 22)
        cx, cy, s = self.cam(t, [(0, *A, .6), (6, *B, .4)])
        img = self.base(cx, cy, s)
        for code, col, t0 in (('CHN', (80, 80, 230), 1.2), ('IND', (40, 150, 245), 1.6), ('JPN', (60, 200, 250), 2.0), ('KOR', (60, 200, 250), 2.0)):
            img = self.region(img, C[code], col, ease((t - t0) / .6), .55, (255, 255, 255))
        img = self.finish(img)
        g = np.zeros((H // 2, W // 2, 3), np.uint8)
        k = ease((t - .5) / 3.0)
        for r in self.routes:
            p = np.array([self.sc(*q) for q in r], np.float32)
            seg = np.cumsum(np.r_[0, np.linalg.norm(np.diff(p, axis=0), axis=1)]); L = seg[-1] * k
            pts = [p[0]]
            for i in range(1, len(p)):
                if seg[i] <= L: pts.append(p[i])
                else:
                    f = (L - seg[i - 1]) / (seg[i] - seg[i - 1]); pts.append(p[i - 1] + (p[i] - p[i - 1]) * f); break
            pts = np.array(pts)
            if len(pts) > 1:
                cv2.polylines(img, [np.int32(pts * 4)], False, (63, 210, 255), 5, cv2.LINE_AA, 2)
                cv2.polylines(g, [np.int32(pts / 2)], False, (63, 210, 255), 5, cv2.LINE_AA)
        img = cv2.add(img, cv2.resize(cv2.GaussianBlur(g, (0, 0), 5), (W, H)))
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        x, y = self.sc(56.4, 26.4); dot(d, x, y, t, 1, 14)
        for lo, la, tx, t0 in ((103, 33, "XITOY", 1.4), (78.5, 22, "HINDISTON", 1.8), (142, 44, "YAPONIYA", 2.2), (121.5, 38.5, "KOREYA", 2.2)):
            a = int(255 * clip((t - t0) / .4))
            if a: x, y = self.sc(lo, la); serif_label(d, x, y, tx, a, F('Tinos-Bold.ttf', 42))
        subtitle(d, t, [(0.3, 3.0, "Bu neftning *80 foizi* Osiyoga ketadi:"), (3.0, 6.0, "*Xitoy, Hindiston, Yaponiya, Koreya*.")])
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------- 5. pipelines ----------
class S5(MapBase):
    dur = 6.0
    def __init__(self): super().__init__('arabia')
    def frame(self, t):
        A = self.px(47.6, 23.0)
        cx, cy, s = self.cam(t, [(0, *A, .56), (6, *A, .6)])
        img = self.base(cx, cy, s)
        img = self.region(img, C['SAU'], (235, 235, 240), ease((t - .2) / .7), .5)
        img = self.region(img, C['ARE'], (90, 200, 70), ease((t - 3.0) / .6), .7)
        img = self.finish(img)
        g = np.zeros((H // 2, W // 2, 3), np.uint8)
        for (p0, p1, t0) in (((49.67, 25.94), (38.06, 24.09), 1.0), ((53.6, 23.8), (56.33, 25.12), 3.4)):
            k = ease((t - t0) / 1.2)
            if k <= 0: continue
            a, b = np.array(self.sc(*p0)), np.array(self.sc(*p1)); e = a + (b - a) * k
            cv2.line(img, tuple(np.int32(a * 4)), tuple(np.int32(e * 4)), (40, 140, 255), 14, cv2.LINE_AA, 2)
            cv2.line(g, tuple(np.int32(a / 2)), tuple(np.int32(e / 2)), (40, 140, 255), 8, cv2.LINE_AA)
        img = cv2.add(img, cv2.resize(cv2.GaussianBlur(g, (0, 0), 5), (W, H)))
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        def pin(lo, la, tx, a):
            x, y = self.sc(lo, la)
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255, a), outline=RED + (a,), width=5)
            d.text((x - d.textlength(tx, font=SMALL) / 2, y - 56), tx, font=SMALL, fill=(255, 255, 255, a), stroke_width=3, stroke_fill=(0, 0, 0, a // 2))
        for lo, la, tx, t0 in ((49.67, 25.94, "ABQAIQ", 1.0), (38.06, 24.09, "YANBU", 2.0), (53.6, 23.8, "HABSHAN", 3.4), (56.33, 25.12, "FUJAYRA", 4.4)):
            a = int(255 * clip((t - t0) / .3))
            if a: pin(lo, la, tx, a)
        a = int(255 * clip((t - .5) / .5))
        x, y = self.sc(44.5, 20.5); serif_label(d, x, y, "SAUDIYA ARABISTONI", a, F('Tinos-Bold.ttf', 44))
        if t > 3.2: x, y = self.sc(54.6, 22.2); serif_label(d, x, y, "BAA", int(255 * clip((t - 3.2) / .4)), F('Tinos-Bold.ttf', 40))
        x, y = self.sc(39.0, 19.5); serif_label(d, x, y, "QIZIL DENGIZ", a, F('Tinos.ttf', 38))
        subtitle(d, t, [(0.3, 3.2, "*Saudiya* quvuri Qizil dengizga boradi,"), (3.2, 6.0, "*BAA* quvuri — Ummon ko'rfaziga.")])
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

# ---------- 7. news ----------
class S7(MapBase):
    dur = 6.5
    def __init__(self): super().__init__('gulf')
    def frame(self, t):
        B, A = self.px(56.2, 26.3), self.px(52.0, 27.2)
        cx, cy, s = self.cam(t, [(0, *B, .9), (3.6, *B, .82), (5.0, *A, .45), (6.5, *A, .43)])
        img = self.base(cx, cy, s)
        if t > 4.4: img = self.region(img, MAR['Persian Gulf'], (250, 205, 150), ease((t - 4.4) / .6), .32, (255, 235, 210))
        img = self.finish(img)
        if t < 4.6: img = cv2.convertScaleAbs(img, alpha=.8)
        im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
        tag = "YANGILIK · 13-IYUN 2025"
        a = int(255 * clip(t / .3) * clip((4.6 - t) / .3))
        if a:
            d.rounded_rectangle([60, 160, 60 + d.textlength(tag, font=SMALL) + 40, 216], 10, fill=RED + (a,))
            d.text((80, 166), tag, font=SMALL, fill=(255, 255, 255, a))
            x, y = self.sc(56.35, 26.55); dot(d, x, y, t, a / 255, 30)
            for i, (dx, dy) in enumerate(((-120, 40), (110, -30), (60, 110))):
                if t > .6 + i * .35:
                    f = (math.sin((t - i) * 9) * .5 + .5); r = 18 + 10 * f; cx2, cy2 = x + dx, y + dy
                    star = [(cx2 + r * math.cos(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else .45), cy2 - r * math.sin(math.pi / 2 + j * math.pi / 5) * (1 if j % 2 == 0 else .45)) for j in range(10)]
                    d.polygon(star, fill=YEL + (a,))
            if t > 1.2:
                aa = int(a * clip((t - 1.2) / .3)); s1 = "NEFT NARXI ▲"
                d.text((W / 2 - d.textlength(s1, font=IN(70)) / 2, 520), s1, font=IN(70), fill=YEL + (aa,), stroke_width=4, stroke_fill=(0, 0, 0, aa // 2))
                v = 69 + 5 * ease((t - 1.6) / 1.2); s2 = f"Brent: $69 → ${v:.0f}"
                d.text((W / 2 - d.textlength(s2, font=IN(38)) / 2, 615), s2, font=IN(38), fill=(255, 255, 255, aa), stroke_width=3, stroke_fill=(0, 0, 0, aa // 2))
        if t > 4.8:
            aa = int(255 * clip((t - 4.8) / .5)); s3 = "Boshqa yo'l yo'q."
            d.text((W / 2 - d.textlength(s3, font=SERIF_BIG) / 2, 760), s3, font=SERIF_BIG, fill=(255, 255, 255, aa), stroke_width=3, stroke_fill=(0, 0, 0, aa // 3))
        subtitle(d, t, [(0.3, 2.6, "Bo'g'oz atrofida tanglik bo'lsa,"), (2.6, 4.8, "*neft narxi* darhol sakraydi."), (4.8, 6.5, "*Boshqa yo'l yo'q.*")])
        d.text((60, H - 100), "Manba: EIA · Imagery: Sentinel-2 cloudless 2024 © EOX", font=F('Poppins-SemiBold.ttf', 20), fill=(255, 255, 255, 150))
        return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

STY = {'s1': S1, 's2': S2, 's3': S3, 's4': S4, 's5': S5, 's6': S6, 's7': S7}
if __name__ == '__main__':
    S = STY[sys.argv[2]]()
    if sys.argv[1] == 'stills':
        cv2.imwrite(f'st_{sys.argv[2]}.jpg', np.hstack([cv2.resize(S.frame(float(x)), (360, 640)) for x in sys.argv[3:]]))
    else:
        for i in range(int(S.dur * FPS)): sys.stdout.buffer.write(S.frame(i / FPS).tobytes())
