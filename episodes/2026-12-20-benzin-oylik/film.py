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

# ============================== SPEC ==============================
DEMO = os.environ.get('DEMO') == '1' or not os.path.exists(f'{OUT}/wt.json')
if DEMO:  # namuna matn (raqamlar faqat namuna uchun, POST QILINMAYDI)
    txt = ("Amerikada oylik bizdan o'n besh baravar ko'p. Lekin go'shtga aylantirsak farq o'n baravar. Xullas, qo'shnilardan boshlaymiz. "
           "Qozog'istonda oylik bizdan ikki baravar ko'p. Rossiyada ikki yarim baravar. Koreyada olti baravar. Germaniyada o'n to'rt baravar. "
           "Amerikada o'n besh baravar, qo'lga to'rt ming to'rt yuz dollar tegadi. Bu oyiga uch yuz kilo go'sht. "
           "Sizningcha, qaysi davlatda yashash yaxshiroq? Izohda yozing.")
    ws = txt.split(); WT = []; t = .3
    for w in ws: d_ = .22 + .045 * len(w); WT.append([round(t, 2), round(t + d_, 2), w]); t += d_ + (.35 if w[-1] in '.?' else .05)
else:
    WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 2.2, 2); END0 = VEND + .25
S = lambda w, a=0: T(w, a)
SOURCE = "Oylik: rasmiy statistika, 2026 (soliqqacha) · AI-92: dekabr 2026 · hisob: @xu11as"
K = dict(xul=S('Xullas'), uzb=S("O'zbekistonda"), kgz=S("Qirg'izistonda"), rus=S('Rossiyada'), kaz=S("Qozog'istonda", 5), yani=S("Ya'ni"), ottiz=S("o'ttiz", 20),
         usa=S('Amerikada'), bizdan=S('bizdan', 24), sab=S('Sababi'), benzin=S('benzin', 29), biz=S('Bizda', 33), dek=S('dekabrda'), siz=S('Sizda'), izoh=S('Izohda'), buni=S('Buni'))
t_xul, t_siz = K['xul'], K['siz']
C = lambda name, l, oy, li, pill=None: dict(name=name, rows=[("1 oylikka", l, ORANGE), ("Oylik", oy, WHITE), ("1 litr AI-92", li, WHITE)], pill=pill)
BEATS = [
    (t_xul, K['uzb'], [], dict(name="HISOB", rows=[("O'rtacha oylik", "÷ 1 litr narxi", WHITE)])),
    (K['uzb'], K['kgz'], [], C("O'ZBEKISTON", "550 litr", "7,27 mln so'm", "13 182 so'm")),
    (K['kgz'], K['rus'], ['KGZ'], C("QIRG'IZISTON", "630 litr", "55 525 som", "87,9 som")),
    (K['rus'], K['kaz'], ['RUS'], C("ROSSIYA", "1 400 litr", "103 014 rubl", "72,3 rubl", "bizdan 2,5 baravar ko'p")),
    (K['kaz'], K['yani'], ['KAZ'], C("QOZOG'ISTON", "1 800 litr", "463 834 tenge", "258 tenge", "bizdan 3 baravar ko'p")),
    (K['yani'], K['usa'], ['KAZ'], dict(name="1 OYLIKKA NECHTA BAK?", rows=[("O'zbekiston", "11 marta", WHITE), ("Qozog'iston", "36 marta", ORANGE)])),
    (K['usa'], K['sab'], ['USA'], dict(name="AQSH", rows=[("1 oylikka", "6 300 litr", ORANGE), ("Oylik", "5 680 $", WHITE), ("1 litr benzin", "0,90 $", WHITE)], pill="bizdan 11 baravar ko'p")),
    (K['sab'], K['biz'], ['KAZ'], dict(name="NEGA?", rows=[])),
    (K['biz'], K['siz'], [], dict(name="O'ZBEKISTON: 1 LITR AI-92", rows=[("8-iyul", "11 800 so'm", WHITE), ("2-dekabr", "13 200 so'm", RED)])),
]
BEATS[7][3].update(name="QOZOG'ISTONDA", rows=[("Oylik", "ko'proq", WHITE), ("Benzin", "arzonroq", ORANGE)])
HOOK = dict(t1=t_xul, iso='KAZ', label="1 oylikka benzin", big="×3", tag=("Qozog'iston vs O'zbekiston", S('benzin')))
BARS = [dict(t0=K['yani'], t1=K['usa'], rows=[("TO'LA BAK (50 litr)", 11, 36, "36 marta", "11 marta")]),
        dict(t0=K['sab'], t1=K['biz'], rows=[("O'RTACHA OYLIK", 7.27, 12.3, "12,3 mln so'm", "7,3 mln"), ("1 LITR BENZIN", 13182, 6850, "~7 000 so'm", "13 200")])]
QUESTION = ("1 OYLIKKA", "NECHA LITR BENZIN?")
t_u, t_k, t_r, t_q, t_a, t_s, t_b = K['uzb'], K['kgz'], K['rus'], K['kaz'], K['usa'], K['sab'], K['biz']
KEYS = [(0, 67, 45.5, 4600), (t_xul - .3, 67, 45.5, 4100), (t_u, 64.5, 41.2, 2300), (t_k - .3, 64.5, 41.2, 2200), (t_k + .5, 73, 41.4, 2000), (t_r - .3, 73, 41.4, 1900),
        (t_r + .7, 92, 58, 9500), (t_q - .3, 92, 58, 9200), (t_q + .6, 67, 47, 4300), (t_a - .3, 67, 46, 4000), (t_a + .9, -98, 39, 5600), (t_s - .4, -98, 39, 5400),
        (t_s + .7, 67, 46, 4300), (t_b - .3, 67, 46, 4200), (t_b + .5, 64.5, 41.2, 2300), (t_siz - .3, 64.5, 41.2, 2200), (t_siz + .8, 66, 45, 6500), (DUR, 66, 45, 7500)]
# ==================================================================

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
def bars(d, t, b):
    a = int(255 * clip((t - b['t0']) / .3) * clip((b['t1'] - t) / .3))
    if a <= 0: return
    x0, x1, y0 = 70, W - 70, 980; y1 = y0 + 40 + 150 * len(b['rows'])
    d.rounded_rectangle([x0, y0, x1, y1], 28, fill=(20, 20, 23, int(a * .94)), outline=(48, 48, 54, a), width=2)
    y = y0 + 30; full = x1 - x0 - 410
    for i, (lab, uz, v, txt, uzt) in enumerate(b['rows']):
        u = ease((t - b['t0'] - .3 - .4 * i) / .9); vmax = max(uz, v)  # har qator o'z masshtabida
        d.text((x0 + 36, y), lab, font=FB(34), fill=WHITE + (a,))
        d.rounded_rectangle([x0 + 36, y + 52, x0 + 36 + max(14, full * uz / vmax), y + 70], 9, fill=UZC + (a,))
        d.text((x0 + 36 + max(14, full * uz / vmax) + 14, y + 44), f"O'zbekiston {uzt}", font=FMd(28), fill=GREY + (a,))
        w_ = full * v / vmax * u
        if w_ > 4: d.rounded_rectangle([x0 + 36, y + 86, x0 + 36 + w_, y + 116], 15, fill=ORANGE + (a,))
        if u > .05: d.text((x0 + 36 + w_ + 16, y + 76), txt, font=FB(40), fill=ORANGE + (int(a * clip(u * 2)),))
        y += 150

NUMS = [(x.split(), n) for x, n in (("besh yuz ellik", "550"), ("olti yuz o'ttiz", "630"), ("ming to'rt yuz", "1 400"), ("ming sakkiz yuz litr", "1 800 litr"), ("o'n bir ming sakkiz yuz", "11 800"),
        ("o'n uch ming ikki yuz", "13 200"), ("olti ming uch yuz", "6 300"), ("yetti ming", "7 000"), ("o'ttiz olti", "36"), ("o'n bir", "11"), ("uch baravar", "3 baravar"), ("ikki baravar", "2 baravar"))]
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

def frame(t):
    v = view(t); img = base_map(v)
    img = glow_fill(img, ['UZB'], v, UZC, .9 * ease((t - 2.2) / .5))
    hk = 1 - ease((t - HOOK['t1'] + .3) / .4)
    img = glow_fill(img, [HOOK['iso']], v, ORANGE, max(hk, 0))
    for t0, t1, isos, c in BEATS:
        k = ease((t - t0) / .45) * (1 - ease((t - t1 + .1) / .35))
        if k > 0: img = glow_fill(img, isos, v, ORANGE, k)
    img = np.clip(img.astype(np.float32) * VIG, 0, 255).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    if hk > 0:  # hook
        a = int(255 * hk); ctext(d, 270, HOOK['label'], FB(64), WHITE, a, 4)
        u = back((t - 1.6) / .5)
        if t > 1.6: f = FB(int(230 * (1.25 - .25 * u))); ctext(d, 350, HOOK['big'], f, ORANGE, int(a * clip((t - 1.6) / .15)), 6)
        if t > HOOK['tag'][1] - .1: pill(d, W / 2, 1150, HOOK['tag'][0], int(a * clip((t - HOOK['tag'][1] + .1) / .25)), FB(40), WHITE, (16, 16, 18))
    for t0, t1, isos, c in BEATS:
        if c and t0 - .05 < t < t1: card(d, c, int(255 * clip((t - t0) / .3) * clip((t1 - .05 - t) / .25)), clip((t - t0 - .15) / .35))
    for b_ in BARS: bars(d, t, b_)
    if t_siz <= t < END0:
        a = int(255 * clip((t - t_siz) / .3)); ctext(d, 300, QUESTION[0], FB(68), WHITE, a, 4); ctext(d, 385, QUESTION[1], FB(68), ORANGE, a, 4)
        if t > S('Izohda') - .1: ai = int(255 * clip((t - S('Izohda') + .1) / .25)); ctext(d, 1300, "IZOHDA YOZING", FB(46), GOLD, ai, 4); xr = W / 2 + d.textlength("IZOHDA YOZING", font=FB(46)) / 2 + 20; d.polygon([(xr, 1318), (xr + 30, 1318), (xr + 15, 1342)], fill=GOLD + (ai,))
    subtitle(d, t)
    cat(d, t, a=int(255 * (1 - clip((t - END0) / .3))))
    ctext(d, H - 50, SOURCE, FMd(22), (200, 200, 205), 170)
    d.text((W - 180, H - 124), "@xu11as", font=FB(28), fill=(255, 255, 255, 220))
    if t >= END0:  # end card
        k = ease((t - END0) / .35); a = int(255 * k); d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(140 * k)))
        d.rounded_rectangle([110, 720, 970, 1120], 28, fill=(20, 20, 23, int(a * .95)), outline=(48, 48, 54, a), width=2)
        pill(d, W / 2, 760, "DUNYO BILAN SOLISHTIRAMIZ", a, FB(28), ORANGE, WHITE); ctext(d, 830, "@xu11as", FB(100), WHITE, a)
        ctext(d, 975, "SIZNINGCHA-CHI? IZOHDA YOZING", FB(36), GOLD, a); pill(d, W / 2, 1040, "+ OBUNA BO'LING", a, FB(28), RED, WHITE)
        cat(d, t, 540, 1330, a)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print(DUR, [round(b[0], 2) for b in BEATS]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
