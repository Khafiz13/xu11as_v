#!/usr/bin/env python3
"""V6 — "Dunyo bilan solishtirish" (19-dek tasdiqlangan namuna uslubi asosida, @xu11as ga moslangan). Faqat SPEC'ni o'zgartiring.
Uslub: qora tekis dunyo xaritasi (relyef yo'q), quruqlik to'q kulrang, tanlangan davlat TO'Q SARIQ + porlash (glow);
tepada qora kartochka: oq nom-pill, qatorlar (kulrang yorliq + katta oq qiymat), to'q sariq "bizdan ×N" pill, qizil foiz;
hook: katta to'q sariq "×15"; oq tag-pill ("go'shtga aylantirsak: ×10"); pastki panel: O'zbekiston (kulrang) vs davlat (to'q sariq) ustunlari;
markaz subtitr (raqam tilla), qora mushuk (kulrang kontur), manba qatori, @xu11as. 1080x1920, 30 fps, 40–55 s.
Needs: ne/ne_10m_admin_0_countries.* (pipeline/setup.sh), out/wt.json (ElevenLabs so'z vaqtlari). DEMO=1 -> wt.json'siz namuna."""
import math, sys, json, os, cv2, numpy as np, shapefile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'; os.makedirs(OUT, exist_ok=True)
PB = '/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'; PMd = '/usr/share/fonts/truetype/google-fonts/Poppins-Medium.ttf'
_FC = {}
def FB(n): return _FC.setdefault(('b', n), ImageFont.truetype(PB, n))
def FMd(n): return _FC.setdefault(('m', n), ImageFont.truetype(PMd, n))
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def back(u): u = min(1, max(0, u)); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def clip(u): return min(1, max(0, u))
WHITE = (255, 255, 255); GREY = (168, 170, 178); ORANGE = (244, 122, 32); RED = (238, 78, 64); GOLD = (246, 176, 82)
OCEAN = (17, 17, 19); LAND = (44, 45, 50); BORDER = (66, 68, 75); UZC = (150, 152, 160)
CAT = True


WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"«»').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
S = T; VEND = WT[-1][1]; DUR = round(VEND + 2.4, 2); END0 = VEND + .25
SOURCE = "Manbalar: Armenpress, news.am, Meduza, Charter97 · 2024–2026 · Suratlar: rasmiy portretlar"
BLUE = (80, 170, 235); FLAGDIR = 'flags/'
K = dict(jav=S('Javob'), bu=S('Bu', S('Javob')), r1=S('Birinchi'), r2=S('Ikkinchi'), r3=S('Uchinchi'), r4=0, r5=0)
K['r4'] = S("To'rtinchi", K['r3'] + 3); K['r5'] = S('Beshinchi', K['r4'] + 3)
K['p4'] = S('Pashinyan', K['r4'] + 1.5); K['y5'] = S('Yerevan', K['r5']); K['siz'] = S('Siz', K['r5']); K['q'] = S('Sizningcha'); K['izoh'] = S('Izohda')
COL = {'BLR': BLUE, 'ARM': ORANGE}
NAME = {'BLR': 'LUKASHENKO', 'ARM': 'PASHINYAN'}
CAP = {'BLR': (27.56, 53.9), 'ARM': (44.51, 40.18)}
# raund: (boshlanish, raqam, sana, [(t, davlat, ism, matn, to'g'ridan-to'g'ri iqtibosmi)])
ROUNDS = [
    (K['r1'], 1, "MAY 2024", [(K['r1'] + 1.6, 'ARM', 'PASHINYAN', "Kollektiv xavfsizlik shartnomasi tashkiloti — ODKBning kamida 2 davlati urushga tayyorlanishda yordam bergan", False)]),
    (K['r2'], 2, "IYUN 2024", [(K['r2'] + 1.0, 'ARM', 'PASHINYAN', "Lukashenko prezident ekan, Belarusga boshqa bormayman", True)]),
    (K['r3'], 3, "YANVAR 2025", [(K['r3'] + 1.6, 'BLR', 'LUKASHENKO', "Pashinyan Armanistonni vayron qilyapti", True)]),
    (K['r4'], 4, "MAY 2026", [(K['r4'] + 1.2, 'BLR', 'LUKASHENKO', "Armaniston kimga kerak?", True),
                              (K['p4'], 'ARM', 'PASHINYAN', "Armaniston endi siz va hamkorlaringiz talagan davlat emas!", True)]),
    (K['r5'], 5, "17-DEKABR 2026", [(K['r5'] + 1.3, 'BLR', 'LUKASHENKO', "Pashinyan saylovdan oldin Makronni olib keldi", False),
                                    (K['y5'], 'ARM', 'PASHINYAN MATBUOT KOTIBI', "U yopiq uchrashuvlar sirini oshkor qilyapti", False)]),
]
REND = [r[0] for r in ROUNDS[1:]] + [K['siz']]
KEYS = [(0, 42, 47, 9000), (K['jav'], 39, 49, 5200), (K['bu'] + .2, 37, 51.6, 3000), (K['siz'] - .2, 37, 51.6, 3000),
        (K['siz'] + 1.0, 55, 46.5, 5200), (K['q'] - .2, 55, 46.5, 5200), (K['q'] + .6, 40, 48, 6500), (DUR, 40, 48, 6500)]
NUMS = [(["ikki", "ming", "yigirma", "to'rtinchi", "yil"], "2024-yil"), (["ikki", "ming", "yigirma", "beshinchi", "yil"], "2025-yil"),
        (["ikki", "ming", "o'n", "ikkinchi", "yilda"], "2012-yilda"), (["o'n", "yettinchi", "dekabr"], "17-dekabr"), (["ikki"], "2")]
# ---------- map data (mercator, world = 1 unit) ----------
def merc(lon, lat):
    lat = np.clip(lat, -84, 84); r_ = np.radians(lat); return lon / 360 + .5, .5 - np.log(np.tan(r_) + 1 / np.cos(r_)) / (2 * math.pi)
EPS = [1.5e-6, 8e-6, 4e-5, 2e-4]
CTRY = {}  # iso -> dict(lods=[[ring float merc]...] per EPS, bb)
def _dp(P, e):  # Douglas-Peucker; scaled so float32 keeps precision
    if len(P) < 5: return P
    return cv2.approxPolyDP((P * 1e4).astype(np.float32), e * 1e4, True).reshape(-1, 2).astype(np.float64) / 1e4
r = shapefile.Reader(D + 'ne/ne_10m_admin_0_countries.shp'); fl = [f.name for f in r.fields[1:]]
for sr in r.iterShapeRecords():
    d = dict(zip(fl, sr.record)); iso = d['ADM0_A3']
    pts = np.array(sr.shape.points); parts = list(sr.shape.parts) + [len(pts)]
    lods = [[] for _ in EPS]; bb = [9, 9, -9, -9]
    for a, b in zip(parts, parts[1:]):
        ring = pts[a:b]
        if len(ring) < 4: continue
        x, y = merc(ring[:, 0], ring[:, 1]); P = np.stack([x, y], 1)
        bb = [min(bb[0], x.min()), min(bb[1], y.min()), max(bb[2], x.max()), max(bb[3], y.max())]
        for k, e in enumerate(EPS):
            if k and max(x.max() - x.min(), y.max() - y.min()) < e * 4: continue
            q = _dp(P, e)
            if len(q) >= 3: lods[k].append(q)
    if iso in CTRY:
        for k in range(len(EPS)): CTRY[iso]['lods'][k] += lods[k]
        ob = CTRY[iso]['bb']; CTRY[iso]['bb'] = [min(ob[0], bb[0]), min(ob[1], bb[1]), max(ob[2], bb[2]), max(ob[3], bb[3])]
    else: CTRY[iso] = dict(lods=lods, bb=bb)

def cam(t):
    for (t0, *a), (t1, *b) in zip(KEYS, KEYS[1:]):
        if t <= t1:
            u = ease((t - t0) / max(t1 - t0, 1e-6)); lon = a[0] + (b[0] - a[0]) * u; lat = a[1] + (b[1] - a[1]) * u
            w = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * u); return lon, lat, w
    return KEYS[-1][1:]
def view(t):
    lon, lat, wkm = cam(t); cx, cy = merc(lon, lat); wm = wkm * 1000 / (40075016 * math.cos(math.radians(lat))); s = W / wm
    return cx, cy, s
def to_px(P, v):
    cx, cy, s = v; return np.stack([(P[:, 0] - cx) * s + W / 2, (P[:, 1] - cy) * s + H * .5], 1)
def lod(s):
    for k in range(len(EPS) - 1, -1, -1):
        if EPS[k] * s < .8: return k
    return 0
def rings(iso, v):
    c = CTRY.get(iso)
    if not c: return []
    cx, cy, s = v; hw, hh = W / 2 / s, H / 2 / s; bb = c['bb']
    if bb[2] < cx - hw or bb[0] > cx + hw or bb[3] < cy - hh or bb[1] > cy + hh: return []
    return [to_px(p, v) for p in c['lods'][lod(s)]]

VIG = None
def base_map(v):
    global VIG
    if VIG is None:
        yy, xx = np.mgrid[0:H, 0:W]
        VIG = (1 - .5 * np.clip(((xx - W / 2) / (W * .8)) ** 2 + ((yy - H * .5) / (H * .65)) ** 2, 0, 1)).astype(np.float32)[..., None]
    img = np.empty((H, W, 3), np.uint8); img[:] = OCEAN[::-1]
    allp = [np.int32(p * 8) for iso in CTRY for p in rings(iso, v)]
    cv2.fillPoly(img, allp, LAND[::-1], cv2.LINE_AA, 3)
    cv2.polylines(img, allp, True, BORDER[::-1], 1, cv2.LINE_AA, 3)
    return img
def glow_fill(img, isos, v, col, k):
    if k <= 0: return img
    polys = [np.int32(p * 8) for iso in isos for p in rings(iso, v)]
    if not polys: return img
    small = np.zeros((H // 4, W // 4), np.uint8)
    cv2.fillPoly(small, [np.int32(p / 4) for p in polys], 255, cv2.LINE_AA, 3)
    g = cv2.resize(cv2.GaussianBlur(small, (0, 0), 9), (W, H)).astype(np.float32)[..., None] / 255 * .85 * k
    img = np.clip(img + g * np.array(col[::-1], np.float32), 0, 255).astype(np.uint8)
    lay = img.copy(); cv2.fillPoly(lay, polys, col[::-1], cv2.LINE_AA, 3)
    return cv2.addWeighted(img, 1 - k, lay, k, 0)

# ---------- text helpers ----------
def ctext(d, y, s, f, col, a, sw=0, x=W / 2):
    d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 10, 12, int(a * .8)))
def pill(d, x, y, s, a, f, bg, fg):
    tw = d.textlength(s, font=f); d.rounded_rectangle([x - tw / 2 - 22, y, x + tw / 2 + 22, y + f.size + 22], (f.size + 22) // 2, fill=bg + (a,))
    d.text((x - tw / 2, y + 7), s, font=f, fill=fg + (a,))
def card(d, c, a, pop):
    if a <= 0: return
    x0, x1, y0 = 54, W - 54, 250; rh = 118; n = len(c['rows']); y1 = y0 + 70 + rh * n + (64 if c.get('pill') else 0)
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=(20, 20, 23, int(a * .94)), outline=(48, 48, 54, a), width=2)
    pill(d, W / 2, y0 - 30, c['name'], a, FB(40), WHITE, (16, 16, 18))
    y = y0 + 64
    for i, (lab, val, col) in enumerate(c['rows']):
        d.text((x0 + 40, y + 22), lab, font=FMd(38), fill=GREY + (a,))
        f = FB(int(74 * (1 + .2 * (1 - pop)))); d.text((x1 - 40 - d.textlength(val, font=f), y), val, font=f, fill=col + (a,))
        if i == 0 and c.get('pill'):
            y += rh - 18; pf = FB(38); tw = d.textlength(c['pill'], font=pf)
            pill(d, x1 - 40 - tw / 2 - 22, y, c['pill'], int(a * clip(pop * 1.5)), pf, ORANGE, WHITE); y += 64 + 18
        else: y += rh
im_ref = [None]
def bars(d, t, b):
    a = int(255 * clip((t - b['t0']) / .3) * clip((b['t1'] - t) / .3))
    if a <= 0: return
    x0, x1, y0 = 70, W - 70, 980; y1 = y0 + 40 + 150 * len(b['rows'])
    d.rounded_rectangle([x0, y0, x1, y1], 28, fill=(20, 20, 23, int(a * .94)), outline=(48, 48, 54, a), width=2)
    y = y0 + 30; full = x1 - x0 - 300
    for i, (lab, uz, v, txt) in enumerate(b['rows']):
        u = ease((t - b['t0'] - .3 - .4 * i) / .9); vmax = max(uz, v)  # har qator o'z masshtabida
        d.text((x0 + 36, y), lab, font=FB(34), fill=WHITE + (a,)); bx = x0 + 106; full_ = full - 70
        flag_icon(im_ref[0], 'UZB', x0 + 36, y + 46, 52, a); flag_icon(im_ref[0], b.get('iso', ''), x0 + 36, y + 86, 52, a)
        d.rounded_rectangle([bx, y + 52, bx + max(14, full_ * uz / vmax), y + 70], 9, fill=UZC + (a,))
        d.text((bx + max(14, full_ * uz / vmax) + 14, y + 44), f"O'zbekiston {uz}", font=FMd(28), fill=GREY + (a,))
        w_ = full_ * v / vmax * u
        if w_ > 4: d.rounded_rectangle([bx, y + 86, bx + w_, y + 116], 15, fill=ORANGE + (a,))
        if u > .05: d.text((bx + w_ + 16, y + 76), txt, font=FB(40), fill=ORANGE + (int(a * clip(u * 2)),))
        y += 150

_FLG = {}
def flag_img(iso):
    if iso not in _FLG:
        pth = D + FLAGDIR + iso + '.png'; _FLG[iso] = cv2.imread(pth) if os.path.exists(pth) else None
    return _FLG[iso]
def flag_icon(im, iso, x, y, w=54, a=255):
    f = flag_img(iso)
    if f is None or a <= 0: return
    h = int(w * f.shape[0] / f.shape[1]); f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
    pi = Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB)).convert('RGBA'); pi.putalpha(a)
    d = ImageDraw.Draw(im, 'RGBA'); d.rectangle([x - 2, y - 2, x + w + 1, y + h + 1], fill=(255, 255, 255, int(a * .9))); im.alpha_composite(pi, (int(x), int(y)))
def flag_wave(im, iso, cx, by, t, w=120, a=255):
    """xaritada davlat ustida hilpirayotgan kichik bayroq (dastasi bilan); (cx, by) — dasta pastki nuqtasi"""
    f = flag_img(iso)
    if f is None or a <= 0: return
    h = int(w * f.shape[0] / f.shape[1]); f = cv2.resize(f, (w, h), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:h + 16, 0:w].astype(np.float32); ph = xx / w * 2 * math.pi - t * 5
    dy = (5 * np.sin(ph) * (xx / w)).astype(np.float32)
    out = cv2.remap(f, xx, yy - 8 - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT); al = cv2.remap(np.full((h, w), a, np.uint8), xx, yy - 8 - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
    out = np.clip(out * (1 + .2 * np.cos(ph) * (xx / w))[..., None], 0, 255).astype(np.uint8)
    pole_h = h + 60; d = ImageDraw.Draw(im, 'RGBA'); d.line([(cx, by), (cx, by - pole_h)], fill=(235, 235, 235, a), width=4)
    d.ellipse([cx - 6, by - 6, cx + 6, by + 6], fill=(255, 255, 255, a))
    rgba = Image.fromarray(np.dstack([cv2.cvtColor(out, cv2.COLOR_BGR2RGB), al])); im.alpha_composite(rgba, (int(cx + 2), int(by - pole_h - 8)))
CENT = {}
def centroid(iso):
    if iso not in CENT:
        R = max(CTRY[iso]['lods'][0], key=len) if iso in CTRY else None; CENT[iso] = None if R is None else R.mean(0)
    return CENT[iso]

FLAGPOS = {'BLR': (28.0, 53.6), 'ARM': (44.8, 40.3), 'UZB': (64, 41)}
_PT = {}
def portrait(im, iso, x, y, sz, a, ring=None):
    if a <= 0: return
    if (iso, sz) not in _PT:
        p = Image.open(D + 'img/' + iso + '.png').convert('RGB').resize((sz, sz), Image.LANCZOS); mk = Image.new('L', (sz * 4, sz * 4), 0)
        ImageDraw.Draw(mk).ellipse([0, 0, sz * 4 - 1, sz * 4 - 1], fill=255); _PT[(iso, sz)] = (p, mk.resize((sz, sz), Image.LANCZOS))
    p, mk = _PT[(iso, sz)]; m = mk.point(lambda v: v * a // 255); pi = p.convert('RGBA'); pi.putalpha(m)
    d = ImageDraw.Draw(im, 'RGBA'); rc = ring or COL[iso]; d.ellipse([x - 5, y - 5, x + sz + 5, y + sz + 5], fill=rc + (a,))
    im.alpha_composite(pi, (int(x), int(y)))
def wrap(d, s, f, mw):
    L = []; cur = ''
    for w in s.split():
        if d.textlength((cur + ' ' + w).strip(), font=f) <= mw: cur = (cur + ' ' + w).strip()
        else: L.append(cur); cur = w
    return L + [cur]
def cur_round(t):
    for i, r in enumerate(ROUNDS):
        if r[0] - .05 <= t < REND[i]: return i, r
    return None, None
def arc_pts(a, b, v, n=40):
    pa = to_px(np.array([merc(*a)]), v)[0]; pb = to_px(np.array([merc(*b)]), v)[0]
    m = (pa + pb) / 2; nrm = np.array([-(pb - pa)[1], (pb - pa)[0]]); nrm = nrm / (np.linalg.norm(nrm) + 1e-9) * np.linalg.norm(pb - pa) * .28
    if nrm[0] < 0: nrm = -nrm
    return [tuple(pa * (1 - u) ** 2 + 2 * (m + nrm) * u * (1 - u) + pb * u * u) for u in np.linspace(0, 1, n)]
def speaker_card(im, d, x0, y0, iso, name, txt, direct, a, pop):
    if a <= 0: return
    f = FB(int((48 if len(txt) > 70 else 58) * (1 + .12 * (1 - pop)))); s = ('«' + txt + '»') if direct else txt
    lines = wrap(d, s, f, W - 2 * x0 - 80); hh = 124 + len(lines) * (f.size + 14) + 20
    d.rounded_rectangle([x0, y0, W - x0, y0 + hh], 30, fill=(20, 20, 23, int(a * .95)), outline=COL[iso] + (a,), width=3)
    if 'KOTIB' in name: flag_icon(im, iso, x0 + 36, y0 + 34, 92, a)
    else: portrait(im, iso, x0 + 30, y0 + 18, 100, a)
    d.text((x0 + 150, y0 + 22), name, font=FB(42), fill=COL[iso] + (a,)); flag_icon(im, iso, x0 + 160 + d.textlength(name, font=FB(42)), y0 + 34, 44, a)
    d.text((x0 + 150, y0 + 72), "Belarus prezidenti" if iso == 'BLR' and 'KOTIB' not in name else ("Armaniston" if iso == 'ARM' else ""), font=FMd(26), fill=GREY + (a,))
    y = y0 + 132
    for L in lines: d.text((x0 + 40, y), L, font=f, fill=WHITE + (a,)); y += f.size + 14
def round_head(d, t, i, r):
    a = int(255 * clip((t - r[0] + .05) / .2) * clip((REND[i] - t) / .25)); u = back((t - r[0]) / .45)
    f = FB(int(84 * (1.5 - .5 * u))); s = f"RAUND {r[1]}"; ctext(d, 112, s, f, WHITE, a, 5)
    pill(d, W / 2, 222, r[2], a, FB(34), ORANGE, WHITE)
    for k in range(5):
        x = W / 2 - 100 + k * 50; on = k < r[1]
        d.ellipse([x - 11, 296 - 11, x + 11, 296 + 11], fill=(ORANGE if on else (60, 60, 66)) + (a,))
def frame(t):
    v = view(t); img = base_map(v)
    vs = ease((t - .4) / .6)
    img = glow_fill(img, ['BLR'], v, BLUE, .55 * vs); img = glow_fill(img, ['ARM'], v, ORANGE, .55 * vs)
    i, r = cur_round(t); spk = None
    if r:
        for ts, iso, *_ in r[3]:
            if t >= ts - .2: spk = (ts, iso)
        if spk: img = glow_fill(img, [spk[1]], v, COL[spk[1]], .45 * ease((t - spk[0] + .2) / .3) * clip((REND[i] - t) / .3))
    if t > K['siz'] - .2: img = glow_fill(img, ['UZB'], v, GOLD, .9 * ease((t - K['siz']) / .5) * (1 - ease((t - K['q'] + .2) / .4)))
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA'); im_ref[0] = im; d = ImageDraw.Draw(im, 'RGBA')
    # zarba yoyi
    if spk:
        ts, iso = spk; u = ease((t - ts + .1) / .6); a = int(255 * clip((REND[i] - t) / .3))
        oth = 'ARM' if iso == 'BLR' else 'BLR'; P = arc_pts(CAP[iso], CAP[oth], v); n = max(2, int(len(P) * u))
        for k in range(0, n - 1, 2): d.line([P[k], P[k + 1]], fill=COL[iso] + (a,), width=7)
        if u < 1: x, y = P[n - 1]; d.ellipse([x - 14, y - 14, x + 14, y + 14], fill=WHITE + (a,))
        else:
            x, y = P[-1]; rr = 20 + 140 * clip((t - ts - .5) / .5); aa = int(a * (1 - clip((t - ts - .5) / .5)))
            d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=COL[iso] + (aa,), width=6)
    for iso in ('BLR', 'ARM'):
        x, y = merc(*FLAGPOS[iso]); P = to_px(np.array([[x, y]]), v)[0]
        if vs > 0: flag_wave(im, iso, P[0], P[1], t, 110, int(255 * vs))
    if t > K['siz']:
        k = ease((t - K['siz'] - .2) / .4) * (1 - ease((t - K['q'] + .2) / .4)); x, y = merc(*FLAGPOS['UZB']); P = to_px(np.array([[x, y]]), v)[0]
        if k > 0: flag_wave(im, 'UZB', P[0], P[1], t, 110, int(255 * k))
    d = ImageDraw.Draw(im, 'RGBA')
    # hook
    if t < K['r1']:
        a = int(255 * clip(1 - (t - K['bu'] + .1) / .3)); u = back(t / .4)
        if a > 0:
            f = FB(int(98 * (1.3 - .3 * u))); ctext(d, 250, "«ARMANISTON", f, WHITE, a, 6); ctext(d, 362, "KIMGA KERAK O'ZI?»", f, WHITE, a, 6)
            ctext(d, 490, "— Belarus prezidenti, may 2026", FMd(36), GREY, a, 3)
            if t > K['jav'] - .1: ap = int(a * clip((t - K['jav'] + .1) / .2)); pill(d, W / 2, 580, "JAVOB — UNDAN HAM QATTIQ", ap, FB(42), ORANGE, WHITE)
        a2 = int(255 * clip((t - K['bu'] + .1) / .3) * clip((K['r1'] - t) / .25))
        if a2 > 0:
            pp = back((t - K['bu']) / .5); y0 = 230
            d.rounded_rectangle([70, y0, W - 70, y0 + 440], 32, fill=(20, 20, 23, int(a2 * .95)), outline=(48, 48, 54, a2), width=2)
            pill(d, W / 2, y0 - 32, "SO'Z JANGI · 5 RAUND", a2, FB(38), WHITE, (16, 16, 18))
            for iso, cx in (('BLR', 290), ('ARM', 790)):
                sz = int(220 * (.8 + .2 * pp)); portrait(im, iso, cx - sz // 2, y0 + 50 + (220 - sz) // 2, sz, a2)
                ctext(d, y0 + 290, NAME[iso], FB(52), COL[iso], a2, x=cx); fx = cx - 90; flag_icon(im, iso, fx, y0 + 370, 46, a2)
                d.text((fx + 58, y0 + 364), "Belarus" if iso == 'BLR' else "Armaniston", font=FMd(32), fill=GREY + (a2,))
            ctext(d, y0 + 110, "VS", FB(int(110 * (1.4 - .4 * pp))), WHITE, a2, 5)
    if r:
        round_head(d, t, i, r)
        sp = r[3]
        for j, (ts, iso, name, txt, direct) in enumerate(sp):
            nxt = sp[j + 1][0] if j + 1 < len(sp) else REND[i]
            a = int(255 * clip((t - ts + .15) / .25) * clip((nxt - .05 - t) / .2)); pop = clip((t - ts) / .35)
            speaker_card(im, d, 54, 350, iso, name, txt, direct, a, pop)
    if K['siz'] <= t < K['q'] - .1:
        a = int(255 * clip((t - K['siz']) / .3) * clip((K['q'] - .1 - t) / .25))
        pill(d, W / 2, 128, "SIZ BILMAYSIZDA", a, FB(44), GOLD, (16, 16, 18))
        card(d, dict(name="O'ZBEKISTON", rows=[("ODKBdan chiqqan yili", "2012", GOLD)]), a, clip((t - K['siz'] - .8) / .35))
    if K['q'] <= t < END0:
        a = int(255 * clip((t - K['q']) / .3)); ctext(d, 280, "KEYINGI RAUND", FB(80), WHITE, a, 5); ctext(d, 380, "QACHON?", FB(80), ORANGE, a, 5)
        if t > K['izoh'] - .1:
            ai = int(255 * clip((t - K['izoh'] + .1) / .25)); ctext(d, 1300, "IZOHDA YOZING", FB(46), GOLD, ai, 4)
            xr = W / 2 + d.textlength("IZOHDA YOZING", font=FB(46)) / 2 + 20; d.polygon([(xr, 1318), (xr + 30, 1318), (xr + 15, 1342)], fill=GOLD + (ai,))
    t_o = S('ODKBning')
    ka = clip((t - t_o + .1) / .3) * clip((K['r2'] - t) / .3) + clip((t - K['siz'] - 1.0) / .3) * clip((K['q'] - .1 - t) / .25)
    if ka > 0:
        a = int(255 * min(1, ka)); y0 = 1505
        d.rounded_rectangle([54, y0, W - 54, y0 + 92], 22, fill=(20, 20, 23, int(a * .95)), outline=(48, 48, 54, a), width=2)
        d.text((80, y0 + 10), "ODKB", font=FB(34), fill=ORANGE + (a,))
        d.text((80 + d.textlength("ODKB ", font=FB(34)), y0 + 12), "— Kollektiv xavfsizlik shartnomasi tashkiloti", font=FMd(30), fill=WHITE + (a,))
        d.text((80, y0 + 52), "Rossiya, Belarus, Armaniston, Qozog'iston, Qirg'iziston, Tojikiston", font=FMd(26), fill=GREY + (a,))
    subtitle(d, t)
    cat(d, t, a=int(255 * (1 - clip((t - END0) / .3))))
    ctext(d, H - 50, SOURCE, FMd(22), (200, 200, 205), 170)
    d.text((W - 180, H - 124), "@xu11as", font=FB(28), fill=(255, 255, 255, 220))
    if t >= END0:
        k = ease((t - END0) / .35); a = int(255 * k); d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(140 * k)))
        d.rounded_rectangle([110, 720, 970, 1120], 28, fill=(20, 20, 23, int(a * .95)), outline=(48, 48, 54, a), width=2)
        pill(d, W / 2, 760, "GEOPOLITIKA · SO'Z JANGI", a, FB(28), ORANGE, WHITE); ctext(d, 830, "@xu11as", FB(100), WHITE, a)
        ctext(d, 975, "KEYINGI RAUND QACHON? IZOHDA", FB(36), GOLD, a); pill(d, W / 2, 1040, "+ OBUNA BO'LING", a, FB(28), RED, WHITE)
        cat(d, t, 540, 1330, a)
    return cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)
def build_subs():
    out = []; i = 0
    while i < len(WT):
        for ks, rep in NUMS:
            n = len(ks)
            if [clean(w[2]) for w in WT[i:i + n]] == ks:
                out.append([WT[i][0], WT[i + n - 1][1], rep + WT[i + n - 1][2][len(clean(WT[i + n - 1][2])):] if WT[i + n - 1][2][-1] in '.,?!' else rep]); i += n; break
        else: out.append(list(WT[i])); i += 1
    lines = []; cur = []
    for w in out:
        cur.append(w)
        if len(cur) >= 3 or w[2][-1] in '.,?!': lines.append(cur); cur = []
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
        if a > 0: d.text((x, y), w, font=SUBF, fill=(GOLD if any(ch.isdigit() for ch in w) else WHITE) + (a,), stroke_width=5, stroke_fill=(10, 8, 6, int(a * .85)))
        x += d.textlength(w, font=SUBF) + sp

def cat(d, t, x0=150, y0=1700, a=255):
    if a <= 0 or not CAT: return
    bob = 3 * math.sin(t * 2.1); x, y = x0, y0 + bob
    for k, grow in (((92, 94, 102, a), 3), ((10, 10, 12, a), 0)):  # kulrang kontur, keyin qora
        d.ellipse([x - 52 - grow, y - 20 - grow, x + 40 + grow, y + 70 + grow], fill=k); d.ellipse([x - 34 - grow, y - 78 - grow, x + 30 + grow, y - 12 + grow], fill=k)
        d.polygon([(x - 32 - grow, y - 58), (x - 30, y - 98 - grow), (x - 8 + grow, y - 72)], fill=k); d.polygon([(x + 28 + grow, y - 58), (x + 26, y - 98 - grow), (x + 4 - grow, y - 72)], fill=k)
        ang = .6 * math.sin(t * 1.6); pts = [(x - 46 - 50 * u * math.cos(ang * u), y + 60 - 70 * u + 20 * math.sin(ang + u * 3)) for u in (i / 13 for i in range(14))]
        d.line(pts, fill=k, width=13 + 2 * grow, joint='curve')
    blink = (t % 3.7) < .12
    for ex in (-16, 12):
        if blink: d.line([(x + ex - 9, y - 46), (x + ex + 9, y - 46)], fill=(240, 240, 240, a), width=3)
        else: d.ellipse([x + ex - 11, y - 57, x + ex + 11, y - 35], fill=(245, 245, 240, a)); d.ellipse([x + ex - 5, y - 52, x + ex + 5, y - 40], fill=(10, 10, 12, a))

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print(DUR, K); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
