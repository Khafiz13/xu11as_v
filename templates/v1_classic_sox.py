import math, sys, cv2, numpy as np, shapefile
from shapely.geometry import shape
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 12.0
z, X0, Y0 = map(int, open('geo.txt').read().split())
M = cv2.imread('mosaic.png')
# grade: a bit more contrast / warmth
M = cv2.convertScaleAbs(M, alpha=1.12, beta=-8)

def px(lon, lat):
    x = (lon + 180) / 360 * 2**z
    r = math.radians(lat)
    y = (1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * 2**z
    return ((x - X0) * 256, (y - Y0) * 256)

r = shapefile.Reader('ne/ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
polys = {}
for sr in r.iterShapeRecords():
    d = dict(zip(fl, sr.record))
    if d['ADM0_A3'] in ('UZB', 'KGZ', 'TJK'):
        g = shape(sr.shape.__geo_interface__)
        polys[d['ADM0_A3']] = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
def ring(p): return np.array([px(*c) for c in p.exterior.coords], np.float32)
sokh = [p for p in polys['UZB'] if abs(p.centroid.x - 71.09) < .1][0]
uzb_rings = [ring(p) for p in polys['UZB']]
kgz_rings = [ring(p) for p in polys['KGZ']]
tjk_rings = [ring(p) for p in polys['TJK']]
sokh_ring = ring(sokh)

# masks on a quarter-size mosaic (warped up later)
q = 4; mh, mw = M.shape[0] // q, M.shape[1] // q
def mask(rings):
    m = np.zeros((mh, mw), np.uint8)
    cv2.fillPoly(m, [np.round(rr / q).astype(np.int32) for rr in rings], 255, cv2.LINE_AA)
    return m
def holes(ps): return [np.array([px(*c) for c in h.coords], np.float32) for p in ps for h in p.interiors]
mU, mS = mask(uzb_rings), mask([sokh_ring])
mK = cv2.subtract(mask(kgz_rings), mask(holes(polys['KGZ'])))

RED = np.array([60, 70, 235], np.float32)   # BGR warm red-orange
BLUE = np.array([240, 120, 40], np.float32)
ORANGE = (61, 166, 255)

# camera keys: (t, cx, cy, scale)  scale = output px per mosaic px
cS = px(sokh.centroid.x, sokh.centroid.y)
cV = px(71.35, 40.25)
cE = px(71.0, 40.12)
keys = [(0, *cV, 0.24), (2.6, *cV, 0.27), (5.2, cS[0], cS[1] - 120, 0.58), (8.4, cS[0], cS[1] - 60, 0.64), (12, cE[0], cE[1] + 120, 0.5)]
def ease(u): return u * u * (3 - 2 * u)
def cam(t):
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / (b[0] - a[0]))
            return [a[i] + (b[i] - a[i]) * u for i in (1, 2, 3)]
    return keys[-1][1:]
def aff(cx, cy, s, k=1):
    return np.float32([[s * k, 0, W / 2 - cx * s], [0, s * k, H / 2 - cy * s]])

F = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
FB = '/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'
import os
if not os.path.exists(FB): FB = F
fK, fH, fL, fS, fT = ImageFont.truetype(F, 34), ImageFont.truetype(FB, 74), ImageFont.truetype(FB, 40), ImageFont.truetype(F, 50), ImageFont.truetype(FB, 44)

hook = "Nega O'zbekistonning bir tumani Qirg'iziston ichida?"
subs = [(3.0, 5.4, "Bu — So'x tumani. O'zbekiston hududi."),
        (5.4, 7.6, "Lekin atrofi butunlay Qirg'iziston."),
        (7.6, 9.8, "80 600 kishi yashaydi — ko'pchiligi tojiklar."),
        (9.8, 12.0, "Chegarasi 135 km. Unda 9 ta post.")]

def wrap(d, text, font, maxw):
    lines, cur = [], ''
    for w in text.split():
        tt = (cur + ' ' + w).strip()
        if d.textlength(tt, font=font) > maxw and cur: lines.append(cur); cur = w
        else: cur = tt
    return lines + [cur]

vig = np.zeros((H, W), np.float32)
yy, xx = np.mgrid[0:H, 0:W]
vig = 1 - 0.55 * np.clip(((xx - W / 2) / (W * .75)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2, 0, 1)
vig3 = cv2.merge([vig] * 3)
grad = np.clip((np.arange(H) - 120) / 480, 0, 1)  # top darkening for headline
topdark = (0.3 + 0.7 * grad).astype(np.float32)[:, None, None]

def frame(t):
    cx, cy, s = cam(t)
    A = aff(cx, cy, s)
    img = cv2.warpAffine(M, A, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT).astype(np.float32)
    Aq = aff(cx, cy, s, q)
    aU = cv2.warpAffine(mU, Aq, (W, H)).astype(np.float32) / 255
    aK = cv2.warpAffine(mK, Aq, (W, H)).astype(np.float32) / 255
    aS = cv2.warpAffine(mS, Aq, (W, H)).astype(np.float32) / 255
    tin = ease(np.clip((t - 1.0) / 1.2, 0, 1))
    # other countries dim slightly, Sokh pulses
    pulse = 0.5 + 0.5 * math.sin(t * 5) if t > 4.2 else 0
    kU = (0.55 * tin)
    kK = (0.55 * tin)
    for a, col, k in ((aU, RED, kU), (aK, BLUE, kK)):
        a3 = (a * k)[..., None]
        img = img * (1 - a3) + (img * 0.3 + col * 0.7) * a3
    if t > 4.0:
        kS = ease(min(1, (t - 4.0) / .8)) * (0.25 + 0.2 * pulse)
        a3 = (aS * kS)[..., None]
        img = img * (1 - a3) + np.array([120, 200, 255], np.float32) * a3
    img = img * vig3 * topdark
    img = np.clip(img, 0, 255).astype(np.uint8)

    # border lines + glow
    glow = np.zeros((H // 4, W // 4, 3), np.uint8)
    def proj(rr): return (rr * s + [W / 2 - cx * s, H / 2 - cy * s])
    draw_k = ease(np.clip((t - 1.4) / 1.6, 0, 1))
    if draw_k > 0:
        for rr in uzb_rings + kgz_rings:
            p = proj(rr); n = max(2, int(len(p) * draw_k))
            pts = np.round(p[:n] * 4).astype(np.int32)
            cv2.polylines(img, [pts], False, (240, 245, 255), 3, cv2.LINE_AA, 2)
            cv2.polylines(glow, [np.round(p[:n] / 4).astype(np.int32)], False, (255, 255, 255), 2, cv2.LINE_AA)
    if t > 4.0:
        p = proj(sokh_ring); k = ease(min(1, (t - 4.0) / 1.0)); n = max(2, int(len(p) * k))
        cv2.polylines(img, [np.round(p[:n] * 4).astype(np.int32)], False, ORANGE, 5, cv2.LINE_AA, 2)
        cv2.polylines(glow, [np.round(p[:n] / 4).astype(np.int32)], False, ORANGE, 4, cv2.LINE_AA)
    glow = cv2.GaussianBlur(glow, (0, 0), 4)
    img = cv2.add(img, cv2.resize(glow, (W, H)))

    # text layer via PIL
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    # headline: kicker + hook typed letter by letter
    d.rectangle([60, 150, 120, 156], fill=(255, 166, 61))
    d.text((60, 170), "G'ALATI GEOGRAFIYA", font=fK, fill=(255, 166, 61))
    nch = int(len(hook) * np.clip(t / 1.6, 0, 1))
    lines = wrap(d, hook, fH, W - 120); y = 225; c = 0
    for ln in lines:
        vis = ln[:max(0, nch - c)]; c += len(ln) + 1
        d.text((60, y), vis, font=fH, fill=(246, 238, 224), stroke_width=2, stroke_fill=(0, 0, 0, 120)); y += 90
    # country labels
    def label(lon, lat, txt, col, t0):
        a = int(255 * np.clip((t - t0) / .5, 0, 1) * np.clip((5.0 - t) / .6, 0, 1))
        if a <= 0: return
        x, y2 = px(lon, lat); x = x * s + W / 2 - cx * s; y2 = y2 * s + H / 2 - cy * s
        tw = d.textlength(txt, font=fL)
        d.rounded_rectangle([x - tw / 2 - 18, y2 - 30, x + tw / 2 + 18, y2 + 30], 14, fill=col + (int(a * .85),))
        d.text((x - tw / 2, y2 - 25), txt, font=fL, fill=(255, 255, 255, a))
    label(71.45, 40.42, "O'ZBEKISTON", (200, 60, 50), 1.6)
    label(71.55, 39.82, "QIRG'IZISTON", (40, 110, 220), 1.9)
    # Sokh pin
    if t > 4.6:
        a = np.clip((t - 4.6) / .4, 0, 1)
        x, y2 = px(71.10, 40.0); x = x * s + W / 2 - cx * s; y2 = y2 * s + H / 2 - cy * s
        for k in range(2):
            rr = 18 + ((t * 1.2 + k * .5) % 1) * 60
            d.ellipse([x - rr, y2 - rr, x + rr, y2 + rr], outline=(255, 166, 61, int(200 * (1 - (rr - 18) / 60) * a)), width=4)
        d.ellipse([x - 14, y2 - 14, x + 14, y2 + 14], fill=(255, 166, 61, int(255 * a)), outline=(255, 255, 255, int(255 * a)), width=4)
        txt = "SO'X · 80 600 KISHI"
        tw = d.textlength(txt, font=fT)
        d.rounded_rectangle([x - tw / 2 - 20, y2 - 120, x + tw / 2 + 20, y2 - 50], 16, fill=(20, 20, 24, int(220 * a)), outline=(255, 166, 61, int(255 * a)), width=3)
        d.text((x - tw / 2, y2 - 112), txt, font=fT, fill=(255, 255, 255, int(255 * a)))
    # distance tag to mainland (~10 km)
    if t > 9.8:
        a = np.clip((t - 9.8) / .5, 0, 1)
        p1 = px(70.995, 40.152); p2 = px(70.959, 40.238)
        P1 = (p1[0] * s + W / 2 - cx * s, p1[1] * s + H / 2 - cy * s); P2 = (p2[0] * s + W / 2 - cx * s, p2[1] * s + H / 2 - cy * s)
        d.line([P1, P2], fill=(255, 255, 255, int(255 * a)), width=5)
        tx = "≈ 10 KM"; tw = d.textlength(tx, font=fL)
        mx, my = P2[0] - tw - 50, P2[1] - 20
        d.rounded_rectangle([mx - 16, my - 6, mx + tw + 16, my + 54], 12, fill=(255, 255, 255, int(235 * a)))
        d.text((mx, my), tx, font=fL, fill=(20, 20, 24, int(255 * a)))
    # subtitles bottom-left, typed letter by letter
    for a0, a1, tx in subs:
        if a0 <= t < a1:
            nch = int(len(tx) * np.clip((t - a0) / .7, 0, 1))
            ls = wrap(d, tx, fS, W - 170); y = 1560; c = 0
            d.rectangle([60, 1560, 68, 1560 + 66 * len(ls) - 8], fill=(255, 166, 61))
            for ln in ls:
                d.text((92, y), ln[:max(0, nch - c)], font=fS, fill=(255, 255, 255), stroke_width=3, stroke_fill=(0, 0, 0, 160)); c += len(ln) + 1; y += 66
    d.text((60, H - 110), "Imagery: Sentinel-2 cloudless © EOX (CC BY-NC-SA 4.0) · Borders: Natural Earth", font=ImageFont.truetype(F, 20), fill=(255, 255, 255, 150))
    d.text((W - 210, H - 120), "@xu11as", font=fT, fill=(255, 255, 255, 220))
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'stills':
        for t in map(float, sys.argv[2:]): cv2.imwrite(f'still_{t:.1f}.jpg', frame(t), [cv2.IMWRITE_JPEG_QUALITY, 85])
    else:
        a, b = int(sys.argv[2]), int(sys.argv[3])
        for i in range(a, b):
            sys.stdout.buffer.write(frame(i / FPS).tobytes())
