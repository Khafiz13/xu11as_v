#!/usr/bin/env python3
"""V5 qorong'i data xarita (templates/v4_v5_styles.py DarkMap uslubi) — 2026-12-19 migratsiya."""
import math, sys, json, os, cv2, numpy as np, shapefile
from shapely.geometry import shape
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'
FD = '/usr/share/fonts/opentype/inter/'; _c = {}
def F(n, w='ExtraBold'):
    if (n, w) not in _c: _c[(n, w)] = ImageFont.truetype(f'{FD}Inter-{w}.otf', n)
    return _c[(n, w)]
MONO = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', 28)
ORANGE = (255, 166, 61); BLUE = (110, 170, 255); RED = (245, 96, 86); GREEN = (90, 214, 150); CREAM = (246, 238, 224); WHITE = (255, 255, 255)
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def clip(u): return min(1, max(0, u))
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.replace('’', "'").replace('ʻ', "'").replace('‘', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
K = dict(xul=T('Xullas'), otgan=T("O'tgan")); K['ming1'] = T('ming', K['otgan']); K['bu'] = T('Bu', K['ming1']); K['ikki'] = T('ikki', K['bu']); K['dey'] = T('Deyarli')
K['eng'] = T('Eng'); K['yetti'] = T('yetti'); K['key'] = T('Keyin'); K['toj'] = T('Tojikiston'); K['qay'] = T('Qayerga'); K['mt'] = T('Ming', K['qay']); K['qash'] = T('Qashqadaryoga')
K['tort'] = T("to'rt", K['qash']); K['lek'] = T('Lekin'); K['olti'] = T('olti', K['lek']); K['asos'] = T('asosan'); K['uch'] = T('Uch', K['asos']); K['ont'] = T("o'n", K['uch'])
K['siz'] = T('Sizningcha'); K['ish'] = T('ishmi'); K['narx'] = T('narxlarmi'); K['tinch'] = T('tinchlikmi'); K['izoh'] = T('Izohda'); K['buni'] = T('Buni')
S = K.__getitem__
VEND = WT[-1][1]; DUR = round(VEND + 2.2, 2); END0 = VEND + .25
SOURCE = "Manba: Milliy statistika qo'mitasi · yanvar–sentabr 2023, 2025, 2026 · Chegaralar: Natural Earth"
# camera: t, lon, lat, px per degree (equirect, cos 41)
KEYS = [(0, 61, 49, 13.5), (S('xul') - .1, 61, 49, 14.5), (S('xul') + 1.2, 64.5, 41, 34), (S('eng') - .2, 64.5, 41, 37), (S('eng') + 1.2, 63, 47, 16), (S('qay') - .2, 64, 46.5, 17.5),
        (S('qay') + 1.2, 64.7, 40.4, 66), (S('lek') - .2, 64.7, 40.4, 69), (S('lek') + 1.3, 66, 44.5, 24), (S('siz') - .2, 66, 44.5, 26), (S('siz') + 1.3, 64.5, 42, 40), (DUR, 64.5, 42, 44)]
def load(path, adm0=True):
    r = shapefile.Reader(path); fl = [f.name for f in r.fields[1:]]; o = {}
    for sr in r.iterShapeRecords():
        d = dict(zip(fl, sr.record))
        if not adm0 and d['adm0_a3'] != 'UZB': continue
        g = shape(sr.shape.__geo_interface__); ps = list(g.geoms) if g.geom_type == 'MultiPolygon' else [g]
        n = d['ADM0_A3'] if adm0 else d['name']
        if not adm0 and n == 'Tashkent': n = 'TashCity' if d['latitude'] > 41.3 else 'Tashkent'
        tol = .03 if adm0 else .006
        o[n] = [np.array(p.simplify(tol).exterior.coords) for p in ps if p.area > (.05 if adm0 else .002)]
    return o
LAND = load(D + 'ne/ne_10m_admin_0_countries.shp'); REG = load(D + 'ne/ne_10m_admin_1_states_provinces.shp', False)
LAND = {k: [p for p in v if p[:, 0].max() > 5 and p[:, 0].min() < 150 and p[:, 1].max() > 5] for k, v in LAND.items()}
LAND.pop('KAB', None)  # Baykonur ijara hududi belgisi kerak emas
LAND['RUS'] = [p for p in LAND['RUS'] if not (32 < p[:, 0].mean() < 37 and 44 < p[:, 1].mean() < 46.5)]  # bahsli hudud bo'yalmaydi
rng = np.random.default_rng(3); n_ = cv2.GaussianBlur(cv2.resize(rng.random((24, 14)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC), (0, 0), 30)
n_ = (n_ - n_.min()) / (n_.max() - n_.min()); BG = np.full((H, W, 3), (24, 20, 18), np.uint8); BG[cv2.Canny((n_ * 22).astype(np.uint8) * 10, 5, 10) > 0] = (52, 46, 40)
SHADE = np.ones((H, 1, 1), np.float32); yy = np.arange(H); SHADE[:, 0, 0] = (.25 + .75 * np.clip((yy - 330) / 260, 0, 1)) * (.3 + .7 * np.clip((1760 - yy) / 300, 0, 1))
C41 = math.cos(math.radians(41))
def cam(t):
    for a, b in zip(KEYS, KEYS[1:]):
        if t <= b[0]:
            u = ease((t - a[0]) / (b[0] - a[0])); return a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u, math.exp(math.log(a[3]) + (math.log(b[3]) - math.log(a[3])) * u)
    return KEYS[-1][1:]
def win(t, a, b, f=.3): return clip((t - a) / f) * clip((b - t) / f)

NUMS = [(["yetti", "yuzdan", "ortiq"], "700 dan ortiq"), (["to'qqiz", "oyda"], "9 oyda"), (["ikki", "ming", "bir", "yuz"], "2 100"), (["ming", "bir", "yuz"], "1 100"), (["ming", "to'rt", "yuztasi"], "1 400 tasi"),
        (["olti", "ming", "to'rt", "yuz"], "6 400"), (["o'n", "to'rt", "ming", "olti", "yuz"], "14 600"), (["to'rt", "kishi"], "4 kishi"), (["uch", "yil"], "3 yil"), (["ikki", "baravar"], "2 baravar")]
HL = {'rossiyadan', "o'zbekistonga", 'toshkent', 'shahriga', "qozog'iston", "qozog'istonga", 'tojikiston', 'qashqadaryoga', "ko'proq", 'butunlay', 'ketayotganlar', "o'zbekistondan", "o'zbekistonni"}
def build():
    out = []; i = 0
    while i < len(WT):
        for seq, rep in NUMS:
            ws = [clean(x[2]) for x in WT[i:i + len(seq)]]
            if ws == seq:
                last = WT[i + len(seq) - 1][2]; p = last[-1] if last[-1] in '.,?!:' else ''
                out.append([WT[i][0], WT[i + len(seq) - 1][1], rep + p]); i += len(seq); break
        else: out.append(list(WT[i])); i += 1
    L, cur = [], []
    for w in out:
        if cur and sum(len(x[2]) + 1 for x in cur) + len(w[2]) > 26: L.append(cur); cur = []
        cur.append(w)
        if len(cur) >= 4 or w[2][-1] in '.?!:,': L.append(cur); cur = []
    if cur: L.append(cur)
    return L
SUBS = build()
def subtitle(d, t):
    line = None
    for L in SUBS:
        if L[0][0] - .05 <= t <= L[-1][1] + .25: line = L
    if not line or t >= END0: return
    f = F(52, 'Bold'); sp = d.textlength(' ', font=f); tw = sum(d.textlength(w[2], font=f) for w in line) + sp * (len(line) - 1); x = W / 2 - tw / 2; y = 1440
    for t0, t1, w in line:
        a = int(255 * clip((t - t0 + .08) / .12)); col = ORANGE if any(c.isdigit() for c in w) or clean(w) in HL else WHITE
        if a: d.text((x, y), w, font=f, fill=col + (a,), stroke_width=4, stroke_fill=(0, 0, 0, int(a * .7)))
        x += d.textlength(w, font=f) + sp
def ct(d, x, y, s, f, col, a, sw=3):
    if a > 0: d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(8, 8, 12, int(a * .8)))
def heading(d, t, t0, t1, tag, lines, size=70):
    a = int(255 * win(t, t0, t1, .22))
    if a <= 0: return
    d.rectangle([60, 190, 120, 196], fill=ORANGE + (a,)); d.text((60, 210), tag, font=F(32, 'Bold'), fill=ORANGE + (a,))
    n = int(sum(map(len, lines)) * clip((t - t0 + (.6 if t0 <= 0 else 0)) / .9)); y = 262; c = 0
    for ln in lines: d.text((60, y), ln[:max(0, n - c)], font=F(size), fill=CREAM + (a,), stroke_width=2, stroke_fill=(0, 0, 0, a // 2)); c += len(ln); y += size + 14
def card(d, x, y, big, small, col, a, size=76):
    if a <= 0: return
    f = F(size); w = max(d.textlength(big, font=f), d.textlength(small, font=F(28, 'Bold'))) + 52; h = size + 74
    d.rounded_rectangle([x - w / 2, y - h / 2, x + w / 2, y + h / 2], 18, fill=(22, 22, 28, int(a * .9)), outline=col + (a,), width=3)
    ct(d, x, y - h / 2 + 10, big, f, WHITE, a, 0); ct(d, x, y + h / 2 - 48, small, F(28, 'Bold'), col, a, 0)
def bars(d, t, a, items, vmax):
    if a <= 0: return
    d.rounded_rectangle([130, 760, 950, 1350], 26, fill=(18, 18, 24, int(a * .9)), outline=(90, 90, 104, a), width=2)
    for i, (lab, v, txt, col, tb) in enumerate(items):
        cx = 340 + i * 400; u = ease((t - tb) / .7); h = 340 * v / vmax * u
        d.rounded_rectangle([cx - 85, 1270 - max(h, 6), cx + 85, 1270], 12, fill=col + (a,)); ct(d, cx, 1284, lab, F(38, 'Bold'), CREAM, a, 0)
        ct(d, cx, 1270 - h - 92, txt, F(70), WHITE, int(a * clip(u * 2)), 3)
CITY = {'MOW': (45, 55.5), 'KAZ': (70, 47.5), 'TJK': (70.5, 38.4), 'TAS': (69.25, 41.3)}
def frame(t):
    lon, lat, sc = cam(t)
    def pr(p): p = np.asarray(p, float).reshape(-1, 2); return np.stack([(p[:, 0] - lon) * sc * C41 + W / 2, -(p[:, 1] - lat) * sc + H / 2 + 20], 1)
    img = BG.copy(); lay = np.zeros_like(img); glow = np.zeros((H // 2, W // 2, 3), np.uint8)
    P = {}
    for code, ps in LAND.items():
        q = [pr(p) for p in ps]; q = [p for p in q if p[:, 0].max() > -50 and p[:, 0].min() < W + 50 and p[:, 1].max() > -50 and p[:, 1].min() < H + 50]
        if not q: continue
        P[code] = [np.int32(np.clip(p, -4000, 5000) * 8) for p in q]
        for p in P[code]: cv2.fillPoly(lay, [p], (46, 42, 40), cv2.LINE_AA, 3)
    for ps in P.values():
        for p in ps: cv2.polylines(lay, [p], True, (84, 78, 72), 2, cv2.LINE_AA, 3)
    img = cv2.max(img, lay)
    hook = 1 - ease((t - S('xul')) / .6); sec = win(t, S('eng') + .3, S('qay') + .5, .5); out = win(t, S('lek') + .2, S('siz') + .6, .5); reg = ease((t - S('qay') - .2) / .6) * (1 - ease((t - S('lek')) / .6))
    k = {'UZB': 1 - reg * .6, 'RUS': max(hook, sec), 'KAZ': max(sec * clip((t - S('key')) / .5), out * clip((t - S('asos') + .4) / .5)), 'TJK': sec * clip((t - S('toj')) / .4)}
    col = {'UZB': ORANGE, 'RUS': RED, 'KAZ': BLUE, 'TJK': GREEN}
    for c, kk in k.items():
        if kk <= 0 or c not in P: continue
        b = col[c][::-1]; fl = img.copy()
        for p in P[c]: cv2.fillPoly(fl, [p], tuple(int(v * .5) for v in b), cv2.LINE_AA, 3)
        img = cv2.addWeighted(img, 1 - .8 * kk, fl, .8 * kk, 0)
        for p in P[c]: cv2.polylines(img, [p], True, tuple(int(v * (.3 + .7 * kk)) for v in b), 3, cv2.LINE_AA, 3); cv2.polylines(glow, [np.int32(p / 2)], True, tuple(int(v * kk) for v in b), 6, cv2.LINE_AA, 3)
    if reg > 0:
        for n, ps in REG.items():
            hot = (n == 'TashCity' and t > S('mt') - .4) or (n == 'Kashkadarya' and t > S('qash')); c = (ORANGE if n == 'TashCity' else RED)[::-1]
            for p in ps:
                q = np.int32(pr(p) * 8)
                if hot:
                    fl = img.copy(); cv2.fillPoly(fl, [q], c, cv2.LINE_AA, 3); img = cv2.addWeighted(img, 1 - .85 * reg, fl, .85 * reg, 0); cv2.polylines(glow, [np.int32(q / 2)], True, tuple(int(v * reg) for v in c), 8, cv2.LINE_AA, 3)
                fl = img.copy(); cv2.polylines(fl, [q], True, WHITE if hot else (120, 130, 150), 3 if hot else 2, cv2.LINE_AA, 3); img = cv2.addWeighted(img, 1 - reg, fl, reg, 0)
    def arc(A, B, kk, c, a):
        nonlocal img
        if kk <= 0 or a <= 0: return
        A, B = pr(CITY[A])[0], pr(CITY[B])[0]; u = np.linspace(0, 1, 70)[:, None]; N = np.array([B[1] - A[1], A[0] - B[0]]) * .22; M = (A + B) / 2 + N
        if N[1] > 0: M = (A + B) / 2 - N
        q = (1 - u) ** 2 * A + 2 * u * (1 - u) * M + u ** 2 * B; n = max(2, int(70 * kk)); b = tuple(int(v * a) for v in c[::-1])
        fl = img.copy(); cv2.polylines(fl, [np.int32(q[:n] * 8)], False, c[::-1], 5, cv2.LINE_AA, 3)
        for j in range(5):
            i = int(((t * .45 + j / 5) % 1) * 69)
            if i < n: cv2.circle(fl, tuple(np.int32(q[i] * 8)), 9 * 8, WHITE, -1, cv2.LINE_AA, 3)
        img = cv2.addWeighted(img, 1 - a, fl, a, 0); cv2.polylines(glow, [np.int32(q[:n] * 4)], False, b, 7, cv2.LINE_AA, 3)
    arc('MOW', 'TAS', max(ease((t + .3) / 1.1) if t < S('eng') else 0, ease((t - S('eng') - .7) / .8)), RED, max(hook, sec))
    arc('KAZ', 'TAS', ease((t - S('key') - .2) / .7), BLUE, sec); arc('TJK', 'TAS', ease((t - S('toj') - .1) / .5), GREEN, sec)
    arc('TAS', 'KAZ', ease((t - S('asos') + .2) / .8), BLUE, out * win(t, S('lek'), S('uch') + .2))
    img = cv2.add(img, cv2.resize(cv2.GaussianBlur(glow, (0, 0), 7), (W, H))); img = (img * SHADE).astype(np.uint8)
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    def lab(lo, la, s, a, c=CREAM, f=None, dy=0):
        x, y = pr((lo, la))[0]; ct(d, x, y - 16 + dy, s, f or F(32), c, int(255 * clip(a)))
    tag = "CHEGARALAR · KO'CHISH"
    heading(d, t, -1, S('xul') - .05, tag, ["Nega odamlar", "Rossiyadan", "O'zbekistonga", "ko'chib kelyapti?"])
    lab(52, 60, "ROSSIYA", max(hook, 0), f=F(44)); lab(63.6, 41.4, "O'ZBEKISTON", hook, f=F(26))
    heading(d, t, S('xul'), S('eng') - .05, tag, ["Chet eldan butunlay", "ko'chib kelganlar"])
    bars(d, t, int(255 * win(t, S('xul') + .4, S('eng') - .05)), [("2025 · 9 oy", 1133, "1 100", (140, 140, 156), S('ming1') - .2), ("2026 · 9 oy", 2114, "2 100", ORANGE, S('ikki') - .2)], 2114)
    a = int(255 * win(t, S('dey'), S('eng') - .05, .2)); 
    if a: card(d, W / 2, 680, "DEYARLI 2 BARAVAR", "bir yilda", ORANGE, a, 46)
    e0, e1 = S('eng') + .2, S('qay') - .05
    heading(d, t, e0 - .2, e1, tag, ["Eng ko'pi", "qayerdan keldi?"])
    if e0 < t < e1:
        for (lo, la), b, s, c, tt in (((50, 60), "728", "ROSSIYA", RED, S('yetti') - .2), ((78, 50), "457", "QOZOG'ISTON", BLUE, S('key') + .4), ((75, 34.5), "173", "TOJIKISTON", GREEN, S('toj') + .1)):
            x, y = pr((lo, la))[0]; card(d, min(max(x, 190), W - 190), y, b, s, c, int(255 * win(t, tt, e1)))
        lab(62.5, 41.6, "O'ZBEKISTON", sec, f=F(26))
    q0, q1 = S('qay'), S('lek') - .05
    heading(d, t, q0, q1, tag, ["Ular qayerga", "joylashyapti?"])
    if q0 < t < q1:
        if t > S('mt') - .4: x, y = pr(CITY['TAS'])[0]; r = 22 + 14 * ((t * 1.2) % 1); d.ellipse([x - r, y - r, x + r, y + r], outline=ORANGE + (int(255 * win(t, S('mt') - .4, q1)),), width=5)
        x, y = pr((68.2, 43.9))[0]; card(d, min(x, W - 230), y, "1 400", "TOSHKENT SHAHRI", ORANGE, int(255 * win(t, S('mt') - .1, q1)), 88)
        x, y = pr((66, 36.6))[0]; card(d, x, y, "4 KISHI", "QASHQADARYO", RED, int(255 * win(t, S('tort') - .2, q1)), 80)
    l0, l1 = S('lek'), S('uch') - .05
    heading(d, t, l0, l1, tag, ["Lekin ketayotganlar", "baribir ko'proq"])
    if l0 < t < l1:
        a = int(255 * win(t, S('olti') - .2, l1)); card(d, 290, 1180, "6 400", "KO'CHIB KETDI", RED, a, 92); card(d, 790, 1180, "2 100", "KO'CHIB KELDI", GREEN, a, 92)
        ct(d, W / 2, 1300, "2026-yil, 9 oyda", F(32, 'Bold'), CREAM, a); lab(67, 49.5, "QOZOG'ISTON", win(t, S('asos'), l1), f=F(40))
    heading(d, t, S('uch'), S('siz') - .05, tag, ["O'zbekistondan", "butunlay ketganlar"])
    bars(d, t, int(255 * win(t, S('uch') + .1, S('siz') - .05)), [("2023 · 9 oy", 14666, "14 600", RED, S('ont') - .2), ("2026 · 9 oy", 6398, "6 400", ORANGE, S('uch') + .3)], 14666)
    heading(d, t, S('siz'), END0, tag, ["Nega endi", "O'zbekistonni", "tanlashyapti?"])
    if S('siz') < t < END0:
        for i, (kk, s, c) in enumerate((('ish', "ISH", ORANGE), ('narx', "NARXLAR", BLUE), ('tinch', "TINCHLIK", GREEN))):
            a = int(255 * win(t, S(kk) - .05, END0, .2)); y = 790 + i * 130
            if a: d.rounded_rectangle([290, y, 790, y + 100], 18, fill=(22, 22, 28, int(a * .92)), outline=c + (a,), width=4); ct(d, W / 2, y + 18, s, F(52), WHITE, a, 0)
        ct(d, W / 2, 1230, "IZOHDA YOZING ↓", F(50), ORANGE, int(255 * win(t, S('izoh') - .05, END0)))
    subtitle(d, t); ct(d, W / 2, H - 60, SOURCE, F(20, 'Medium'), CREAM, 170, 0); d.text((W - 190, H - 130), "@xu11as", font=F(30), fill=WHITE + (220,))
    if t >= END0:
        a = ease((t - END0) / .35); d.rectangle([0, 0, W, H], fill=(8, 8, 12, int(150 * a))); a = int(255 * a)
        d.rounded_rectangle([110, 740, 970, 1140], 28, fill=(22, 22, 28, a), outline=ORANGE + (a,), width=3)
        ct(d, W / 2, 790, "HIDDEN ORIGINS", F(34, 'Bold'), ORANGE, a, 0); ct(d, W / 2, 840, "@xu11as", F(104), WHITE, a, 0); ct(d, W / 2, 1000, "+ OBUNA BO'LING", F(50), CREAM, a, 0)
    return cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
if __name__ == '__main__':
    if sys.argv[1] == '--keys': print({k: round(v, 2) for k, v in K.items()}, DUR, SUBS); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; fr = [cv2.resize(frame(x), (432, 768), interpolation=cv2.INTER_AREA) for x in ts]
        cv2.imwrite(f'{OUT}/{sys.argv[3]}.jpg', np.hstack(fr)); sys.exit()
    for i in range(int(sys.argv[2]), min(int(sys.argv[3]), int(DUR * FPS))): sys.stdout.buffer.write(frame(i / FPS).tobytes())
