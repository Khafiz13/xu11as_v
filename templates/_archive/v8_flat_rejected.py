#!/usr/bin/env python3
"""V8 "Plakat" — tekis vektor explainer (20-dek muallif bergan namunadan FAQAT dizayn; mavzu/matn/ovoz olinmagan).
Dizayn: yorqin bir rangli fonlar (to'q sariq, ko'k, firuza) + naqsh (to'lqin / quyosh nurlari), tekis illyustratsiyalar
(tog'+daryo, to'g'on+suv sathi, GES, tarozi, suv tomchisi+narx yorlig'i, pul taxlamlari), stilize xarita (pastel davlatlar + relyef soyasi,
katta ko'k strelka ichida oqib turgan oq chiziqlar), qiyshiq "skotch" yorliqlar (Anton shrift: qizil/oq/qora/sariq/ko'k, yirtiq uchlar, soya),
chapda tepada kichik qora seriya tegi, kichik qora skotch-subtitr (kalit so'z sariq). Rasmlar faqat rasmiy/ochiq manbadan, taniqli shaxs fotosi yo'q.
Ishlatish: SPEC'dagi SCENES (sahna turi + parametrlar + vaqt) va TAPES'ni mavzuga qarab yoz. DEMO=1 -> wt.json'siz namuna."""
import math, sys, json, os, cv2, numpy as np, shapefile
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, SS = 1080, 1920, 30, 2          # SS: supersampling
WW, HH = W * SS, H * SS
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'; os.makedirs(OUT, exist_ok=True)
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'
ROBO = '/usr/share/fonts/truetype/google-fonts/ofl/roboto/Roboto[wdth,wght].ttf'
_FC = {}
def FA(n): return _FC.setdefault(('a', n), ImageFont.truetype(ANTON, int(n)))
def FR(n):
    if ('r', n) not in _FC:
        f = ImageFont.truetype(ROBO, int(n))
        try: f.set_variation_by_axes([700, 75])   # wght 700, wdth 75 (condensed)
        except Exception: pass
        _FC[('r', n)] = f
    return _FC[('r', n)]
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def back(u): u = min(1, max(0, u)); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def clip(u): return min(1, max(0, u))
RED = (204, 52, 48); CREAM = (242, 238, 228); INK = (34, 34, 38); YEL = (240, 202, 70); BLUE = (44, 92, 206); WHITE = (255, 255, 255)
ORANGE = (240, 150, 70); SKY = (150, 196, 232); TEALBG = (38, 150, 140); NAVY = (52, 74, 160); GREEN = (70, 170, 90); BROWN = (110, 66, 44)
WATER = (90, 190, 236); MONEY = (60, 170, 90)

# ============================== SPEC ==============================
SERIES = "HIDDEN ORIGINS"
DEMO = os.environ.get('DEMO') == '1' or not os.path.exists(f'{OUT}/wt.json')
if DEMO:  # NAMUNA (faqat dizayn; raqamlar shartli, joylanmaydi)
    txt = ("Biz ichadigan suv qayerdan keladi? Daryo tog'lardan boshlanadi. Qishda suv to'g'onda to'planadi, "
           "yozda esa dalalarga oqadi. Tog'dagi GESlar qishda tok ishlab chiqaradi. Kelishuv bo'yicha yozgi suv qishki tokka almashadi. "
           "Ammo suvning narxi bormi? Sizningcha, qo'shni suv sotishi kerakmi?")
    WT = []; t = .4
    for w in txt.split(): d_ = .2 + .045 * len(w); WT.append([round(t, 2), round(t + d_, 2), w]); t += d_ + (.3 if w[-1] in '.,?' else .04)
else:
    WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 2.0, 2); END0 = VEND + .25
S = T
t_daryo = S('Daryo'); t_qish = S('Qishda'); t_tog = S("Tog'dagi"); t_kel = S('Kelishuv'); t_ammo = S('Ammo'); t_siz = S('Sizningcha,')
# SAHNALAR: (t0, sahna turi, parametrlar) — keyingi sahna boshlanguncha davom etadi
SCENES = [
    (0, 'map', dict(center=(68.5, 41.0), wkm=2600, zoom_to=2100,
                    countries={'UZB': ("O'ZBEKISTON", (240, 196, 80)), 'KGZ': ("QIRG'IZISTON", (214, 70, 92)), 'TJK': ("TOJIKISTON", (150, 110, 190)),
                               'KAZ': ("QOZOG'ISTON", (150, 200, 150)), 'TKM': ("TURKMANISTON", (220, 200, 150)), 'AFG': ("AFG'ONISTON", (214, 196, 160))},
                    arrow=[(75.0, 41.6), (72.5, 41.3), (70.2, 40.9)], arrow_t0=1.2)),
    (t_daryo, 'mountain_river', {}),
    (t_qish, 'dam', dict(level_from=.35, level_to=.7, money=False)),
    (t_tog, 'ges', {}),
    (t_kel, 'scales', dict(left="YOZGI SUV", right="QISHKI TOK")),
    (t_ammo, 'drop', dict(tag="$")),
    (t_siz, 'map', dict(center=(70.0, 41.0), wkm=1500, zoom_to=1300,
                        countries={'UZB': ("O'ZBEKISTON", (240, 196, 80)), 'KGZ': ("QIRG'IZISTON", (214, 70, 92)), 'TJK': ("TOJIKISTON", (150, 110, 190)),
                                   'KAZ': ("QOZOG'ISTON", (150, 200, 150))}, arrow=[(74.5, 41.6), (72.3, 41.2), (70.6, 40.95)], arrow_t0=0.3)),
]
# SKOTCH yorliqlar: (t0, t1, matn, rang (bg, fg), y, o'lcham, burilish gradus)
TAPES = [
    (.2, t_daryo - .1, "NEGA SHUNDAY?", (BLUE, WHITE), 150, 40, -2),
    (.4, t_daryo - .1, "SUV QAYERDAN KELADI?", (RED, WHITE), 215, 86, -2),
    (1.6, t_daryo - .1, "NAMUNA · DIZAYN", (CREAM, INK), 340, 40, -1),
    (t_daryo + .1, t_qish - .1, "DARYO TOG'DAN BOSHLANADI", (INK, WHITE), 170, 58, -1.5),
    (t_qish + .1, t_tog - .1, "QISHDA — TO'PLAYDI", (CREAM, INK), 330, 62, -2),
    (t_tog + .1, t_kel - .1, "QISHDA: KO'PROQ TOK", (YEL, INK), 1640, 58, -2),
    (t_kel + .1, t_ammo - .1, "KELISHUV: SUV = TOK", (YEL, INK), 180, 58, -2),
    (t_ammo + .1, t_siz - .1, "SUVNING NARXI BORMI?", (RED, WHITE), 220, 70, -2),
    (t_siz + .1, END0, "SIZNINGCHA?", (INK, WHITE), 190, 70, -2),
]
SOURCE = "NAMUNA: raqamlar shartli · xarita: Natural Earth"
YELW = {'tog\'lardan', 'to\'g\'onda', 'yozda', 'tok', 'narxi', 'sotishi'}
# ==================================================================

# ---------- primitives (drawn on SSx canvas) ----------
def P(x, y): return (x * SS, y * SS)
def poly(d, pts, col): d.polygon([P(*p) for p in pts], fill=col)
def tape(img, text, bg, fg, cx, y, size, rot, a=255, sc=1.0):
    """qiyshiq skotch yorliq: yirtiq uchlar, soya"""
    if a <= 0 or sc <= 0: return
    f = FA(size * SS * sc); d0 = ImageDraw.Draw(img)
    lines = text.split('\n'); tw = max(d0.textlength(l, font=f) for l in lines); lh = f.size * 1.18
    pw, ph = tw + 60 * SS * sc, lh * len(lines) + 26 * SS * sc
    layer = Image.new('RGBA', (int(pw + 40 * SS), int(ph + 40 * SS)), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
    ox, oy = 20 * SS, 20 * SS; zz = 9 * SS * sc; n = max(3, int(ph / zz))
    left = [(ox + (zz if i % 2 else 0), oy + ph * i / n) for i in range(n + 1)]; right = [(ox + pw - (zz if i % 2 else 0), oy + ph * i / n) for i in range(n, -1, -1)]
    shp = [(x + 8 * SS, y + 10 * SS) for x, y in left + right]
    d.polygon(shp, fill=(0, 0, 0, int(a * .35))); d.polygon(left + right, fill=bg + (a,))
    for i, l in enumerate(lines): d.text((ox + 30 * SS * sc, oy + 8 * SS * sc + i * lh), l, font=f, fill=fg + (a,))
    layer = layer.rotate(-rot, expand=True, resample=Image.BICUBIC)
    img.alpha_composite(layer, (int(cx * SS - layer.width / 2), int(y * SS - 20 * SS)))
def waves_bg(d, col, t, amp=10, gap=70):
    d.rectangle([0, 0, WW, HH], fill=col)
    dark = tuple(max(0, c - 22) for c in col)
    for row in range(-1, H // gap + 2):
        y0 = row * gap + (t * 12) % gap
        pts = [P(x, y0 + amp * math.sin(x / 38 + row)) for x in range(-20, W + 40, 12)]
        d.line(pts, fill=dark, width=5 * SS)
def sun_bg(d, col, t, cx=W / 2, cy=H * .45):
    d.rectangle([0, 0, WW, HH], fill=col); lit = tuple(min(255, c + 14) for c in col)
    for k in range(18):
        a0 = k * 2 * math.pi / 18 + t * .05
        d.polygon([P(cx, cy), P(cx + 2600 * math.cos(a0), cy + 2600 * math.sin(a0)), P(cx + 2600 * math.cos(a0 + .17), cy + 2600 * math.sin(a0 + .17))], fill=lit)
def mountain(d, x, base, w, h, col, cap=True):
    poly(d, [(x - w / 2, base), (x, base - h), (x + w / 2, base)], col)
    if cap: poly(d, [(x - w * .13, base - h * .74), (x, base - h), (x + w * .13, base - h * .74), (x + w * .04, base - h * .68), (x - w * .03, base - h * .76)], WHITE)
def tree(d, x, y, s, col=(46, 110, 70)):
    poly(d, [(x - 26 * s, y), (x, y - 80 * s), (x + 26 * s, y)], col); d.rectangle([P(x - 4 * s, y), P(x + 4 * s, y + 14 * s)], fill=(90, 60, 40))
def bolt(d, x, y, s, col=YEL):
    poly(d, [(x + 6 * s, y - 40 * s), (x - 18 * s, y + 4 * s), (x - 2 * s, y + 4 * s), (x - 8 * s, y + 40 * s), (x + 18 * s, y - 6 * s), (x + 2 * s, y - 6 * s)], col)
def droplet(d, x, y, s, col=WATER, hl=True):
    """tomchi: (x, y) — pastki doira markazi"""
    th = np.linspace(0, 2 * math.pi, 80); r = 70 * s
    pts = [(x + r * math.sin(q) * math.sin(q / 2), y - r * .35 - r * 1.1 * math.cos(q)) for q in th]
    poly(d, pts, col)
    if hl: d.ellipse([P(x - r * .55, y - r * .2), P(x - r * .2, y + r * .3)], fill=(230, 246, 255))
def money_stack(d, x, base, n, s=1.0):
    for i in range(n):
        y = base - i * 22 * s; d.rounded_rectangle([P(x, y - 20 * s), P(x + 96 * s, y)], 4 * SS, fill=MONEY, outline=(30, 110, 60), width=2 * SS)
        d.ellipse([P(x + 40 * s, y - 15 * s), P(x + 56 * s, y - 5 * s)], fill=(30, 110, 60))
def snowflake(d, x, y, r, col=(235, 245, 255)):
    for k in range(6):
        a = k * math.pi / 3; x1, y1 = x + r * math.cos(a), y + r * math.sin(a)
        d.line([P(x, y), P(x1, y1)], fill=col, width=int(14 * SS * r / 120))
        for f_ in (.55, .78):
            xm, ym = x + r * f_ * math.cos(a), y + r * f_ * math.sin(a)
            for s_ in (-1, 1): d.line([P(xm, ym), P(xm + r * .22 * math.cos(a + s_ * .8), ym + r * .22 * math.sin(a + s_ * .8))], fill=col, width=int(12 * SS * r / 120))

# ---------- map ----------
SHP = shapefile.Reader(D + 'ne/ne_10m_admin_0_countries.shp'); _fl = [f.name for f in SHP.fields[1:]]
CPOLY = {}
for sr in SHP.iterShapeRecords():
    iso = dict(zip(_fl, sr.record))['ADM0_A3']; pts = np.array(sr.shape.points); parts = list(sr.shape.parts) + [len(pts)]
    if not (pts[:, 0].max() > 40 and pts[:, 0].min() < 95 and pts[:, 1].max() > 25 and pts[:, 1].min() < 60): continue
    CPOLY[iso] = [pts[a:b] for a, b in zip(parts, parts[1:]) if b - a > 3]
DEM = None
if os.path.exists(D + 'uz_dem.npy'):
    DEM = np.load(D + 'uz_dem.npy').astype(np.float32); _z, _X0, _Y0 = map(int, open(D + 'uz.geo').read().split())
def merc(lon, lat):
    lat = np.radians(np.clip(lat, -84, 84)); return np.asarray(lon) / 360 + .5, .5 - np.log(np.tan(lat) + 1 / np.cos(lat)) / (2 * math.pi)
def mview(center, wkm):
    cx, cy = merc(*center); s = W / (wkm * 1000 / (40075016 * math.cos(math.radians(center[1])))); return cx, cy, s
def m2s(lon, lat, v):
    x, y = merc(lon, lat); return np.stack([(x - v[0]) * v[2] + W / 2, (y - v[1]) * v[2] + H * .5], -1)
HS = {}
def hillshade_screen(v):
    """relyef soyasi (kulrang) ekran o'lchamida"""
    if DEM is None: return None
    key = tuple(round(q, 5) for q in v)
    if key in HS: return HS[key]
    n = 2 ** _z * 256; ys, xs = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    mx = (xs - W / 2) / v[2] + v[0]; my = (ys - H * .5) / v[2] + v[1]
    tx = (mx * n - _X0 * 256).astype(np.float32); ty = (my * n - _Y0 * 256).astype(np.float32)
    e = cv2.remap(DEM, tx, ty, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    gy, gx = np.gradient(e / 400.0); hs = np.clip(.85 + (-gx - gy) * .8, .62, 1.12)
    edge = np.minimum.reduce([tx, ty, DEM.shape[1] - 1 - tx, DEM.shape[0] - 1 - ty]); wgt = np.clip(edge / 120.0, 0, 1); hs = 1 + (hs - 1) * wgt
    hs = cv2.resize(cv2.GaussianBlur(hs.astype(np.float32), (0, 0), 1), (WW, HH)); HS.clear(); HS[key] = hs; return hs

def scene_map(img, d, tl, p, t):
    u = ease(tl / 6); wkm = p['wkm'] + (p.get('zoom_to', p['wkm']) - p['wkm']) * u; v = mview(p['center'], wkm)
    d.rectangle([0, 0, WW, HH], fill=(40, 56, 112))   # dengiz/fon: to'q ko'k
    for iso, R in CPOLY.items():
        col = p['countries'].get(iso, ("", (214, 196, 160)))[1]
        for r_ in R: d.polygon([tuple(q) for q in (m2s(r_[:, 0], r_[:, 1], v) * SS)], fill=col)
    arr = np.asarray(img).astype(np.float32); hs = hillshade_screen(v)
    if hs is not None: arr[..., :3] = np.clip(arr[..., :3] * hs[..., None], 0, 255)
    img.paste(Image.fromarray(arr.astype(np.uint8)), (0, 0)); d = ImageDraw.Draw(img)
    for iso, R in CPOLY.items():
        for r_ in R: d.line([tuple(q) for q in (m2s(r_[:, 0], r_[:, 1], v) * SS)], fill=(255, 255, 255, 200), width=3 * SS)
    for iso, (name, col) in p['countries'].items():
        if not name or iso not in CPOLY: continue
        R = max(CPOLY[iso], key=len); c = m2s(*R.mean(0), v)
        f = FA(44 * SS); tw = d.textlength(name, font=f)
        d.text((c[0] * SS - tw / 2, c[1] * SS - 30 * SS), name, font=f, fill=(250, 236, 200), stroke_width=4 * SS, stroke_fill=(40, 34, 30))
    if p.get('arrow') and tl > p.get('arrow_t0', 0):
        k = ease((tl - p['arrow_t0']) / .8); A = np.array(p['arrow']); pts = []
        for a_, b_ in zip(A, A[1:]): pts += [a_ + (b_ - a_) * q for q in np.linspace(0, 1, 20)]
        S_ = m2s(np.array(pts)[:, 0], np.array(pts)[:, 1], v); n = max(2, int(len(S_) * k)); S_ = S_[:n]
        d.line([tuple(q * SS) for q in S_], fill=(30, 110, 210), width=64 * SS, joint='curve')
        L = np.cumsum(np.r_[0, np.hypot(*np.diff(S_, axis=0).T)]); off = (t * 90) % 70
        for i in range(len(S_) - 1):
            if ((L[i] + off) % 70) < 34: d.line([tuple(S_[i] * SS), tuple(S_[i + 1] * SS)], fill=WHITE, width=18 * SS)
        if n > 3:
            dv = S_[-1] - S_[-4]; dv = dv / (np.hypot(*dv) + 1e-6); nv = np.array([-dv[1], dv[0]]); tip = S_[-1] + dv * 70
            poly(d, [tuple(tip), tuple(S_[-1] + nv * 70), tuple(S_[-1] - nv * 70)], (30, 110, 210))
    return d
def scene_mountain_river(img, d, tl, p, t):
    d.rectangle([0, 0, WW, HH], fill=SKY); d.ellipse([P(700, 140), P(980, 420)], fill=(250, 220, 120))
    for x, h, w, c in ((180, 780, 760, (110, 120, 190)), (620, 960, 900, (90, 100, 180)), (1000, 700, 700, (120, 130, 200))): mountain(d, x, 1000, w, h, c)
    poly(d, [(0, 1000), (W, 1000), (W, H), (0, H)], GREEN)
    for x, h in ((300, 520), (760, 600)): poly(d, [(x - 330, 1300), (x, 1300 - h), (x + 330, 1300)], (40, 110, 70))
    path = [(540 + 70 * math.sin(y / 140), y) for y in range(1000, H + 40, 20)]
    for i, (x, y) in enumerate(path): d.ellipse([P(x - 40 - y / 22, y - 26), P(x + 40 + y / 22, y + 26)], fill=WATER)
    off = (tl * 160) % 120
    for x, y in path:
        if (y + off) % 120 < 40: d.line([P(x - 2, y), P(x + 2, y + 18)], fill=WHITE, width=8 * SS)
    for x, y, s in ((120, 1120, 1.0), (180, 1180, .8), (900, 1150, 1.1), (960, 1240, .9), (250, 1500, 1.3), (850, 1600, 1.4)): tree(d, x, y, s)
    return d
def scene_dam(img, d, tl, p, t):
    d.rectangle([0, 0, WW, HH], fill=ORANGE); lvl = p['level_from'] + (p['level_to'] - p['level_from']) * ease(tl / 3)
    top, bot = 380, 1500; wl = bot - (bot - top) * lvl
    poly(d, [(0, wl), (330, wl), (330, bot), (0, bot)], WATER)
    d.line([P(x, wl + 8 * math.sin(x / 30 + tl * 3)) for x in range(0, 340, 8)], fill=WHITE, width=5 * SS)
    poly(d, [(330, top), (470, top), (600, bot), (330, bot)], (220, 222, 228))
    for k in range(1, 10): y = top + (bot - top) * k / 10; d.line([P(330, y), P(470 + 130 * k / 10, y)], fill=(160, 162, 170), width=3 * SS)
    d.line([P(x, wl + 8 * math.sin(x / 30 + tl * 3)) for x in range(600, W + 10, 8)], fill=WHITE, width=5 * SS)
    poly(d, [(0, bot), (W, bot), (W, H), (0, H)], (70, 44, 30)); poly(d, [(600, bot - 60), (W, bot - 60), (W, bot), (600, bot)], (80, 200, 110))
    for k in range(5): d.rectangle([P(620 + k * 90, bot - 80), P(660 + k * 90, bot - 60)], fill=WATER)
    if p.get('money'):
        for i, n in enumerate((4, 6, 8)): money_stack(d, 650 + i * 120, bot - 70, int(n * ease((tl - .5 - .3 * i) / .8)))
    return d
def scene_ges(img, d, tl, p, t):
    sun_bg(d, NAVY, tl); snowflake(d, 160, 330, 120)
    poly(d, [(420, 1500), (900, 620), (1300, 1500)], (150, 40, 44)); poly(d, [(820, 760), (900, 620), (980, 760)], WHITE)
    d.rounded_rectangle([P(300, 760), P(620, 980)], 8 * SS, fill=CREAM, outline=INK, width=6 * SS); d.rectangle([P(300, 760), P(620, 800)], fill=(150, 150, 150))
    d.text(P(330, 840), "GES", font=FA(90 * SS), fill=INK)
    cx, cy = 545, 890; d.ellipse([P(cx - 55, cy - 55), P(cx + 55, cy + 55)], outline=INK, width=8 * SS, fill=(200, 220, 240))
    for k in range(6):
        a = k * math.pi / 3 + tl * 4; d.line([P(cx, cy), P(cx + 50 * math.cos(a), cy + 50 * math.sin(a))], fill=INK, width=7 * SS)
    for x in (40, 190): poly(d, [(x, 1100), (x + 70, 1040), (x + 140, 1100)], (130, 40, 50)); d.rectangle([P(x + 10, 1100), P(x + 130, 1200)], fill=CREAM)
    d.ellipse([P(500, 1280), P(1150, 1420)], fill=WATER, outline=(30, 90, 170), width=6 * SS)
    bolt(d, 380, 640, 1.4 + .15 * math.sin(tl * 5), (255, 220, 80, 160))
    return d
def scene_scales(img, d, tl, p, t):
    waves_bg(d, TEALBG, tl); ang = math.radians(6 * math.sin(tl * 1.6)); cx, cy = 540, 760
    d.rectangle([P(cx - 14, cy), P(cx + 14, 1500)], fill=INK); d.rectangle([P(cx - 120, 1500), P(cx + 120, 1530)], fill=INK)
    L = (cx - 320 * math.cos(ang), cy - 320 * math.sin(ang)); R = (cx + 320 * math.cos(ang), cy + 320 * math.sin(ang))
    d.line([P(*L), P(*R)], fill=YEL, width=26 * SS); d.ellipse([P(cx - 26, cy - 26), P(cx + 26, cy + 26)], fill=YEL)
    for (x, y), side in ((L, 'l'), (R, 'r')):
        d.line([P(x, y), P(x - 160, y + 330)], fill=INK, width=4 * SS); d.line([P(x, y), P(x + 160, y + 330)], fill=INK, width=4 * SS)
        d.chord([P(x - 170, y + 250), P(x + 170, y + 410)], 0, 180, fill=CREAM)
        if side == 'l': droplet(d, x - 40, y + 300, .7); droplet(d, x + 40, y + 300, .7); droplet(d, x, y + 270, .8)
        else: bolt(d, x, y + 260, 1.6)
        lab = p['left'] if side == 'l' else p['right']; f = FA(50 * SS); tw = d.textlength(lab, font=f)
        d.text((x * SS - tw / 2, (y + 430) * SS), lab, font=f, fill=CREAM, stroke_width=3 * SS, stroke_fill=INK)
    return d
def scene_drop(img, d, tl, p, t):
    waves_bg(d, (40, 110, 220), tl); s = 3.2 * back(tl / .6)
    droplet(d, 540, 1150, s); sw = math.sin(tl * 2.2) * 10
    tx, ty = 800, 700; layer = Image.new('RGBA', (260 * SS, 150 * SS), (0, 0, 0, 0)); ld = ImageDraw.Draw(layer)
    ld.polygon([(0, 75 * SS), (50 * SS, 0), (250 * SS, 0), (250 * SS, 150 * SS), (50 * SS, 150 * SS)], fill=YEL)
    ld.ellipse([30 * SS, 62 * SS, 56 * SS, 88 * SS], fill=(40, 110, 220)); ld.text((120 * SS, 10 * SS), p.get('tag', '$'), font=FA(110 * SS), fill=INK)
    layer = layer.rotate(-30 + sw, expand=True, resample=Image.BICUBIC); img.alpha_composite(layer, (int(tx * SS), int(ty * SS)))
    d = ImageDraw.Draw(img); d.line([P(700, 860), P(830, 760)], fill=INK, width=5 * SS); return d
SCN = {'map': scene_map, 'mountain_river': scene_mountain_river, 'dam': scene_dam, 'ges': scene_ges, 'scales': scene_scales, 'drop': scene_drop}

# ---------- subtitles ----------
_MD = ImageDraw.Draw(Image.new('RGB', (8, 8)))
def build_lines():
    L = []; cur = []
    for w in WT:
        if cur and (len(cur) >= 3 or _MD.textlength(' '.join(x[2] for x in cur + [w]), font=FR(50)) > 640): L.append(cur); cur = []
        cur.append(w)
        if w[2][-1] in '.,?!—': L.append(cur); cur = []
    if cur: L.append(cur)
    return L
SUBS = build_lines()
def subtitle(img, t):
    line = None
    for L_ in SUBS:
        if L_[0][0] - .05 <= t <= L_[-1][1] + .15: line = L_
    if not line or t >= END0: return
    d = ImageDraw.Draw(img); f = FR(50 * SS); sp = d.textlength(' ', font=f); ws = [w[2] for w in line]
    tw = sum(d.textlength(w, font=f) for w in ws) + sp * (len(ws) - 1); x = WW / 2 - tw / 2; y = 1340 * SS
    d.rectangle([x - 26 * SS + 8 * SS, y - 12 * SS + 10 * SS, x + tw + 26 * SS + 8 * SS, y + 74 * SS + 10 * SS], fill=(0, 0, 0, 90))
    d.rectangle([x - 26 * SS, y - 12 * SS, x + tw + 26 * SS, y + 74 * SS], fill=INK)
    for w in ws:
        d.text((x, y), w, font=f, fill=YEL if (clean(w) in {clean(g) for g in YELW} or any(c.isdigit() for c in w)) else WHITE); x += d.textlength(w, font=f) + sp

def frame(t):
    img = Image.new('RGBA', (WW, HH), (0, 0, 0, 255)); d = ImageDraw.Draw(img)
    cur = SCENES[0]
    for sc in SCENES:
        if t >= sc[0]: cur = sc
    tl = t - cur[0]; d = SCN[cur[1]](img, d, tl, cur[2], t)
    # sahna almashishi: 0,25 s tez aralashish
    for t0, typ, p in SCENES[1:]:
        if t0 <= t < t0 + .25:
            prev = [s for s in SCENES if s[0] < t0][-1]; pim = Image.new('RGBA', (WW, HH), (0, 0, 0, 255))
            SCN[prev[1]](pim, ImageDraw.Draw(pim), t - prev[0], prev[2], t); k = ease((t - t0) / .25)
            img = Image.blend(pim, img, k)
    for t0, t1, txt, (bg, fg), y, size, rot in TAPES:
        if t0 < t < t1:
            a = int(255 * clip((t1 - t) / .15)); tape(img, txt, bg, fg, W / 2, y, size, rot, a, back((t - t0) / .35))
    # seriya tegi
    d = ImageDraw.Draw(img); f = FR(26 * SS); s = '  '.join(SERIES); tw = d.textlength(s, font=f)
    d.rectangle([P(40, 40), (40 * SS + tw + 28 * SS, 86 * SS)], fill=INK); d.text(P(54, 46), s, font=f, fill=WHITE)
    subtitle(img, t)
    d = ImageDraw.Draw(img); d.text(P(W - 150, H - 110), "@xu11as", font=FR(28 * SS), fill=(255, 255, 255, 220), stroke_width=2 * SS, stroke_fill=(0, 0, 0, 120))
    f = FR(18 * SS); tw = d.textlength(SOURCE, font=f); d.text(((WW - tw) / 2, (H - 50) * SS), SOURCE, font=f, fill=(255, 255, 255, 170))
    if t >= END0:
        k = ease((t - END0) / .35); ov = Image.new('RGBA', (WW, HH), (0, 0, 0, int(150 * k))); img.alpha_composite(ov)
        tape(img, "@xu11as", INK, WHITE, W / 2, 800, 110, -2, int(255 * k)); tape(img, "IZOHDA YOZING", YEL, INK, W / 2, 1000, 60, -2, int(255 * k))
        tape(img, "+ OBUNA BO'LING", RED, WHITE, W / 2, 1120, 46, -1, int(255 * k))
    out = cv2.resize(cv2.cvtColor(np.asarray(img.convert('RGB')), cv2.COLOR_RGB2BGR), (W, H), interpolation=cv2.INTER_AREA)
    return out

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print(DUR, [round(s[0], 2) for s in SCENES]); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
