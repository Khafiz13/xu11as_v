#!/usr/bin/env python3
"""V8 "Afsona" — multfilm-biografiya (20-dek muallif bergan namunadan DIZAYN + TALQIN; faqat shu versiya uchun).
TALQIN (tartib o'zgarmaydi):
 1) seriya hook: bayroqlar + siluetlar, "HAR XALQ TARIXIDAGI ENG ZO'R ODAM"  2) globus/xarita -> davlat nomi katta qizil -> tug'ilgan joy + yil (yozuv-teg)
 3) qahramon 1-shaxsda iqtibos + katta ism (quyosh nurlari fonida)  4) g'alati OCHIQ SAVOL ("lekin uni ... deb masxara qilishgan") — javobi oxirida
 5) qisqa faktlar zanjiri (katta tilla yil/yosh: "34 YOSHIDA", "1402")  6) bitta MIF muhri (afsonani fosh qilish)  7) ochiq savol javobi
 8) qulash/vafot  9) ikki qismli hazil-xulosa ("Shohlar qo'rqdi. ... esa to'xtata olmadi.")  10) "AFSONA" kartasi  11) "KEYINGI QAYSI DAVLAT?" (izohga)
 Gaplar qisqa (3–8 so'z), faktlar tekshirilgan, sanalar va raqamlar aniq.
DIZAYN: chibi multfilm qahramon (AI rasm — real foto emas; xarakter bitta asos rasmdan edit bilan, yuz/kiyim bir xil), chizilgan sahnalar,
sekin Ken Burns + kesishda tez kirish, chapda tepada yozuv-mashinka teg (joy, yil + "_" kursor), markazda katta Anton subtitr (so'zma-so'z yig'iladi,
kalit so'z sariq, qora kontur), tepada katta tilla sarlavha (yil/yosh/ism), MIF qizil muhri, oxirida yulduzli fon.
Ishlatish: SPEC'ni yoz. Kerak: img/*.png sahnalar, img/char_rgba.png (qahramon, fonsiz), uz.png/.geo (xarita), out/wt.json."""
import math, sys, json, os, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
D = os.path.dirname(os.path.abspath(__file__)) + '/'; OUT = D + 'out'
ANTON = '/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf'; MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
_FC = {}
def FA(n): return _FC.setdefault(('a', int(n)), ImageFont.truetype(ANTON, int(n)))
def FMo(n): return _FC.setdefault(('m', int(n)), ImageFont.truetype(MONO, int(n)))
def ease(u): u = min(1, max(0, u)); return u * u * (3 - 2 * u)
def back(u): u = min(1, max(0, u)); c = 1.7; return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
def clip(u): return min(1, max(0, u))
GOLD = (255, 205, 60); WHITE = (255, 255, 255); RED = (214, 40, 40); INK = (12, 12, 14)

# ============================== SPEC ==============================
WT = [w for w in json.load(open(f'{OUT}/wt.json')) if w[2] not in ('—', '-') and not w[2].endswith(']')]
def clean(s): return s.replace('’', "'").strip('.,?!:"—').lower()
NUMS = [("bir ming sakkiz yuz o'ttiz ikkinchi", "1832-"), ("bir ming sakkiz yuz oltmish ikkinchi", "1862-"), ("bir ming sakkiz yuz yetmish oltinchi", "1876-"),
        ("bir ming sakkiz yuz to'qson beshinchi", "1895-"), ("bir ming to'qqiz yuz yettinchi", "1907-"), ("o'n sakkiz", "18"), ("to'qson besh", "95")]   # ovozda so'z, ekranda raqam
def merge_nums(ws):
    out = []; i = 0
    while i < len(ws):
        for k, rep in NUMS:
            n = len(k.split())
            if ' '.join(clean(x[2]) for x in ws[i:i + n]) == k:
                last = ws[i + n - 1][2]; tail = last[len(last.rstrip('.,?!:')):]
                nxt = ws[i + n][2] if rep.endswith('-') and i + n < len(ws) else None
                if nxt: out.append([ws[i][0], ws[i + n][1], rep + nxt]); i += n + 1
                else: out.append([ws[i][0], ws[i + n - 1][1], rep + tail]); i += n
                break
        else: out.append(ws[i]); i += 1
    return out
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
    raise KeyError(word)
S = T
VEND = WT[-1][1]; DUR = round(VEND + 1.6, 2)
K = dict(qirg=T("Qirg'izistondan."), men=T('Men'), lekin=T('Lekin'), on=T("o'n"), qochoq=T('Qochoq'), b1832=T('Bir', 15), b1862=T('Bir', 20),
         qoqon=T("Qo'qon"), buxoro=T('Buxoro'), dodxoh=T('dodxoh'), b1876=T('Bir', 29), uni=T('Uni'), bu=T('Bu', 37), eng=T('Eng', 40), b1895=T('bir', 41),
         b1907=T('Bir', 51), toqson=T("to'qson", 53), xonlar=T('Xonlar', 55), bugun=T('Bugun'), surati=T('surati'), tarix=T('Tarixdagi'), keyin=T('Keyingi'))
SERIES = ("HAR XALQ TARIXIDAGI", "ENG ZO'R ODAM")
NAME = "QURMONJON"
SCENES = [(0, 'flags'), (K['qirg'] - 1.2, 'map'), (K['men'] - .1, 'img/hero.png'), (K['lekin'] - .1, 'img/flee.png'), (K['b1832'] - .1, 'img/wedding.png'),
          (K['qoqon'] - .1, 'img/title.png'), (K['b1876'] - .1, 'img/army.png'), (K['uni'] - .1, 'img/hero.png'), (K['eng'] - .1, 'img/mourn.png'),
          (K['b1907'] - .1, 'img/old.png'), (K['xonlar'] - .1, 'img/title.png'), (K['bugun'] - .1, 'img/hero.png'), (K['keyin'] - .1, 'stars')]
TAGS = [(K['men'], K['lekin'] - .1, "ALAY TOG'LARI", "1811-YIL"), (K['lekin'], K['b1832'] - .1, "18 YOSHIDA", "TO'YDAN QOCHDI"),
        (K['b1832'], K['b1862'] - .1, "ALAY, 1832", "OLIMBEKKA TURMUSH"), (K['qoqon'], K['b1876'] - .1, "QO'QON VA BUXORO", "DODXOH UNVONI"),
        (K['b1876'], K['uni'] - .1, "ALAY, 1876", "ROSSIYA QO'SHINI"), (K['eng'], K['b1907'] - .1, "1895-YIL", "ENG OG'IR KUN"),
        (K['b1907'], K['xonlar'] - .1, "MADI, 1907", "VAFOT ETDI"), (K['bugun'], K['tarix'] - .1, "50 SOMLIK", "QIRG'IZ PULI")]
TITLES = [(K['men'] + .3, K['lekin'] - .1, NAME, GOLD, 250), (K['on'] + .2, K['qochoq'] - .1, "18 YOSHIDA", GOLD, 250),
          (K['qochoq'] + .1, K['b1832'] - .1, "QOCHOQ KELIN?", (240, 240, 240), 250), (K['b1832'] + .2, K['b1862'] - .1, "1832", GOLD, 250),
          (K['b1862'] + .2, K['qoqon'] - .1, "1862", GOLD, 250), (K['dodxoh'], K['b1876'] - .1, "DODXOH", GOLD, 250),
          (K['b1876'] + .2, K['uni'] - .1, "1876", GOLD, 250), (K['uni'] + .1, K['bu'] - .1, "MALIKA?", (240, 240, 240), 250),
          (K['b1895'] + .2, K['b1907'] - .1, "1895", GOLD, 250), (K['b1907'] + .2, K['toqson'] - .1, "1907", GOLD, 250),
          (K['toqson'], K['xonlar'] - .1, "95 YOSHIDA", GOLD, 250), (K['surati'], K['tarix'] - .1, "50 SOM", GOLD, 250),
          (K['tarix'] + .1, K['keyin'] - .1, "AFSONA", GOLD, 250)]
STAMP = (K['bu'] - .05, K['eng'] - .1, "AFSONA")          # qizil MIF muhri
LABELS = [(K['qoqon'], "QO'QON", .30, .74), (K['buxoro'], "BUXORO", .70, .78)]   # rasm ustidagi kichik yorliqlar
LABEL_END = K['b1876'] - .1
MAPCFG = dict(country="QIRG'IZISTON", iso="KGZ", flag="img/flag.png", pin=(72.9, 39.7), globe_lon=(15, 74.5), globe_lat=(25, 41.5),
              center0=(74.7, 41.3, 1100), center1=(73.3, 40.0, 520))   # flag: Wikimedia Commons PD bayroq PNG (960px)
YELW = {'zo\'r', 'qurmonjon', 'qochib', 'qochoq', 'dodxoh', 'afsona', 'malikasi', 'o\'ldirildi', 'o\'ldirdi', 'urushmadi', 'qamchibekni', 'vafot',
        'afsonaviy', 'pulida', 'xalqini', 'qirg\'indan', 'hukmdori', 'hukmdorga', 'og\'ir'}
SOURCE = "Rasmlar: AI multfilm (real foto emas) · Xarita: Sentinel-2 © EOX · Bayroq: Wikimedia Commons"
# ==================================================================

_IM = {}
def scene_img(path):
    if path not in _IM:
        im = cv2.imread(D + path); h, w = im.shape[:2]; s = max(W / w, H / h) * 1.12
        _IM[path] = cv2.resize(im, (int(w * s), int(h * s)), interpolation=cv2.INTER_CUBIC)
    return _IM[path]
def kenburns(path, tl, dur):
    im = scene_img(path); h, w = im.shape[:2]
    z = 1.0 + .06 * clip(tl / max(dur, .1)) + .10 * (1 - back(tl / .35))   # tez kirish + sekin yaqinlashish
    M = np.float32([[z * W / (w / 1.12), 0, 0], [0, z * W / (w / 1.12), 0]])
    sc = z * max(W / (w / 1.12), H / (h / 1.12)) / 1.12
    M = np.float32([[sc, 0, W / 2 - sc * w / 2], [0, sc, H / 2 - sc * h / 2]])
    return cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

# --- flags intro ---
def flag(name):
    f = np.zeros((H, W, 3), np.uint8)
    if name == 'uk':
        f[:] = (110, 36, 1); cv2.line(f, (0, 0), (W, H), (255, 255, 255), 220); cv2.line(f, (W, 0), (0, H), (255, 255, 255), 220)
        cv2.line(f, (0, 0), (W, H), (51, 33, 200), 80); cv2.line(f, (W, 0), (0, H), (51, 33, 200), 80)
        cv2.rectangle(f, (W // 2 - 170, 0), (W // 2 + 170, H), (255, 255, 255), -1); cv2.rectangle(f, (0, H // 2 - 170), (W, H // 2 + 170), (255, 255, 255), -1)
        cv2.rectangle(f, (W // 2 - 100, 0), (W // 2 + 100, H), (51, 33, 200), -1); cv2.rectangle(f, (0, H // 2 - 100), (W, H // 2 + 100), (51, 33, 200), -1)
    elif name == 'jp': f[:] = (255, 255, 255); cv2.circle(f, (W // 2, H // 2), 330, (45, 0, 188), -1, cv2.LINE_AA)
    elif name == 'fr': f[:, :360] = (164, 85, 0); f[:, 360:720] = (255, 255, 255); f[:, 720:] = (53, 65, 239)
    elif name == 'tr': f[:] = (21, 10, 227); cv2.circle(f, (W // 2 - 60, H // 2), 260, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(f, (W // 2 + 10, H // 2), 210, (21, 10, 227), -1, cv2.LINE_AA)
    elif name == 'kg' and FLAG is not None:
        fh, fw = FLAG.shape[:2]; sc = max(W / fw, H / fh); big = cv2.resize(FLAG, (int(fw * sc) + 1, int(fh * sc) + 1), interpolation=cv2.INTER_CUBIC)
        y0 = (big.shape[0] - H) // 2; x0 = (big.shape[1] - W) // 2; f[:] = big[y0:y0 + H, x0:x0 + W]
    elif name == 'uz':
        f[:H // 3] = (181, 135, 0); f[H // 3:2 * H // 3] = (255, 255, 255); f[2 * H // 3:] = (58, 175, 30)
        f[H // 3 - 14:H // 3 + 14] = (47, 47, 206); f[2 * H // 3 - 14:2 * H // 3 + 14] = (47, 47, 206)
        cv2.circle(f, (300, 320), 150, (255, 255, 255), -1, cv2.LINE_AA); cv2.circle(f, (350, 320), 140, (181, 135, 0), -1, cv2.LINE_AA)
    # matoga o'xshash to'lqin soyasi
    yy, xx = np.mgrid[0:H, 0:W]; sh = (1 + .14 * np.sin(xx / 90 + yy / 260)).astype(np.float32)[..., None]
    return np.clip(f * sh * .82, 0, 255).astype(np.uint8)
_FL = {}
CHAR = cv2.imread(D + 'img/char_rgba.png', cv2.IMREAD_UNCHANGED)
def silhouette(img, a=1.0, glow=GOLD):
    ch = cv2.resize(CHAR, (int(CHAR.shape[1] * 1.05), int(CHAR.shape[0] * 1.05))); al = ch[..., 3:4].astype(np.float32) / 255
    h, w = ch.shape[:2]; x0, y0 = (W - w) // 2, H - h - 60
    g = cv2.GaussianBlur(ch[..., 3], (0, 0), 14).astype(np.float32)[..., None] / 255
    roi = img[y0:y0 + h, x0:x0 + w].astype(np.float32)
    roi = np.clip(roi + g * np.array(glow[::-1]) * .9 * a, 0, 255); roi = roi * (1 - al * a) + 8 * al * a
    img[y0:y0 + h, x0:x0 + w] = roi.astype(np.uint8)
def flags_scene(t):
    seq = ['uk', 'jp', 'tr', 'uz', 'kg']; i = min(len(seq) - 1, int(t / .33)); n = seq[i]
    if n not in _FL: _FL[n] = flag(n)
    img = _FL[n].copy(); silhouette(img, 1.0); return img
# --- map: globus -> mamlakat (oltin chegara, tashqarisi xira) + bayroq ---
import shapefile
MAPT = cv2.imread(D + 'uz.png'); mz, mX0, mY0 = map(int, open(D + 'uz.geo').read().split())
WORLD = cv2.imread(D + 'world.png')                           # pipeline/fetch.py mosaic('world', 3, -180, 179.9, -85, 85)
_r = shapefile.Reader(D + 'ne/ne_10m_admin_0_countries.shp'); _fl = [f.name for f in _r.fields[1:]]
CRINGS = []
for _sr in _r.iterShapeRecords():
    if dict(zip(_fl, _sr.record))['ADM0_A3'] == MAPCFG['iso']:
        _p = np.array(_sr.shape.points); _pp = list(_sr.shape.parts) + [len(_p)]
        CRINGS = [_p[a_:b_] for a_, b_ in zip(_pp, _pp[1:]) if b_ - a_ > 3]
FLAG = cv2.imread(D + MAPCFG['flag']) if os.path.exists(D + MAPCFG['flag']) else None
def merc_px(lon, lat):
    n = 2 ** mz * 256; la = np.radians(np.asarray(lat, dtype=np.float64))
    return (np.asarray(lon) + 180) / 360 * n - mX0 * 256, (1 - np.log(np.tan(la) + 1 / np.cos(la)) / math.pi) / 2 * n - mY0 * 256
GYs, GXs = np.mgrid[0:H // 2, 0:W // 2].astype(np.float32) * 2
def globe(lon0, lat0, R, cy=H * .5):
    """ortografik globus: sun'iy yo'ldosh teksturasi, atmosfera, mamlakat oltin"""
    x = (GXs - W / 2) / R; y = -(GYs - cy) / R; rr = x * x + y * y; inside = rr <= 1; z = np.sqrt(np.clip(1 - rr, 0, 1))
    la0, lo0 = math.radians(lat0), math.radians(lon0)
    lat = np.arcsin(np.clip(z * math.sin(la0) + y * math.cos(la0), -1, 1)); lon = lo0 + np.arctan2(x, z * math.cos(la0) - y * math.sin(la0))
    n = WORLD.shape[1]; tx = ((np.degrees(lon) + 180) % 360) / 360 * n
    ty = (1 - np.log(np.tan(np.clip(lat, -1.45, 1.45)) + 1 / np.cos(np.clip(lat, -1.45, 1.45))) / math.pi) / 2 * n
    tex = cv2.remap(WORLD, tx.astype(np.float32), ty.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    shade = (.35 + .75 * np.clip(z * .8 + x * -.25 + y * .2, 0, 1))[..., None]
    g = np.where(inside[..., None], np.clip(tex * shade, 0, 255), 0).astype(np.uint8)
    img = cv2.resize(g, (W, H)); m = cv2.resize(inside.astype(np.uint8) * 255, (W, H)).astype(np.float32)[..., None] / 255
    img = (img * m + STARS * (1 - m)).astype(np.uint8)
    halo = np.zeros((H // 4, W // 4), np.uint8); cv2.circle(halo, (W // 8, int(cy / 4)), int(R / 4), 255, 2)
    halo = cv2.resize(cv2.GaussianBlur(halo, (0, 0), 3), (W, H)).astype(np.float32)[..., None] / 255
    img = np.clip(img + halo * np.array([255, 200, 120]) * 1.3, 0, 255).astype(np.uint8)
    def proj(P):
        la = np.radians(P[:, 1]); lo = np.radians(P[:, 0]) - lo0
        xx = np.cos(la) * np.sin(lo); yy = math.cos(la0) * np.sin(la) - math.sin(la0) * np.cos(la) * np.cos(lo)
        vis = (math.sin(la0) * np.sin(la) + math.cos(la0) * np.cos(la) * np.cos(lo)) > 0
        return np.stack([W / 2 + xx * R, cy - yy * R], 1), vis
    return img, proj
def stars_bg():
    rng = np.random.default_rng(3); img = np.zeros((H, W, 3), np.uint8); img[:] = (24, 10, 6)
    for _ in range(420):
        x, y = rng.integers(0, W), rng.integers(0, H); b = int(rng.integers(90, 255)); cv2.circle(img, (int(x), int(y)), int(rng.integers(1, 3)), (b, b, b), -1, cv2.LINE_AA)
    return img
STARS = stars_bg()
def gold_country(img, polys, fill_a):
    lay = img.copy()
    for P in polys: cv2.fillPoly(lay, [np.int32(P * 8)], (40, 175, 245), cv2.LINE_AA, 3)
    img = cv2.addWeighted(img, 1 - fill_a, lay, fill_a, 0)
    sm = np.zeros((H // 4, W // 4), np.uint8); cv2.polylines(sm, [np.int32(P / 4 * 8) for P in polys], True, 255, 3, cv2.LINE_AA, 3)
    gl = cv2.resize(cv2.GaussianBlur(sm, (0, 0), 5), (W, H)).astype(np.float32)[..., None] / 255
    img = np.clip(img + gl * np.array([60, 190, 255]) * .6, 0, 255).astype(np.uint8)
    cv2.polylines(img, [np.int32(P * 8) for P in polys], True, (70, 215, 255), 3, cv2.LINE_AA, 3)
    return img
T_GLOBE = 1.25                                                   # globus qismi davomiyligi (s)
def map_scene(tl):
    if tl < T_GLOBE:  # 1) kosmosdan globus aylanib mamlakatga keladi
        u = ease(tl / T_GLOBE); lo = MAPCFG['globe_lon'][0] + (MAPCFG['globe_lon'][1] - MAPCFG['globe_lon'][0]) * u
        la = MAPCFG['globe_lat'][0] + (MAPCFG['globe_lat'][1] - MAPCFG['globe_lat'][0]) * u; R = 400 + 260 * u + 900 * ease((tl - T_GLOBE + .35) / .35)
        img, proj = globe(lo, la, R)
        polys = []
        for Rg in CRINGS:
            P, vis = proj(Rg)
            if vis.mean() > .5: polys.append(P)
        img = gold_country(img, polys, .55 + .25 * math.sin(tl * 8))
        if tl > T_GLOBE - .2: img = cv2.addWeighted(img, clip((T_GLOBE - tl) / .2), np.full_like(img, 255), 1 - clip((T_GLOBE - tl) / .2), 0)
        return img, None
    t2 = tl - T_GLOBE; c0, c1 = MAPCFG['center0'], MAPCFG['center1']; u = ease(t2 / 2.4)  # 2) sun'iy yo'ldosh xaritasi
    lon = c0[0] + (c1[0] - c0[0]) * u; lat = c0[1] + (c1[1] - c0[1]) * u; wkm = math.exp(math.log(c0[2]) + (math.log(c1[2]) - math.log(c0[2])) * u)
    cx, cy = merc_px(lon, lat); mpp = 40075016 * math.cos(math.radians(lat)) / (2 ** mz * 256); s = W / (wkm * 1000 / mpp)
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    img = cv2.warpAffine(MAPT, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    polys = [np.stack([s * merc_px(Rg[:, 0], Rg[:, 1])[0] + M[0, 2], s * merc_px(Rg[:, 0], Rg[:, 1])[1] + M[1, 2]], 1) for Rg in CRINGS]
    inside = np.zeros((H, W), np.uint8)
    for P in polys: cv2.fillPoly(inside, [np.int32(P)], 255)
    inside = cv2.GaussianBlur(inside, (0, 0), 3).astype(np.float32)[..., None] / 255
    img = (img * (.38 + .62 * inside)).astype(np.uint8)            # tashqarisi xira
    img = gold_country(img, polys, .05)
    px, py = merc_px(*MAPCFG['pin']); return img, (s * px + M[0, 2], s * py + M[1, 2])
def wave_flag(im, t, x0, y0, w):
    """hilpirab turgan bayroq kartochkasi (soyali)"""
    if FLAG is None: return
    h = int(w * FLAG.shape[0] / FLAG.shape[1]); f = cv2.resize(FLAG, (w, h), interpolation=cv2.INTER_AREA)
    yy, xx = np.mgrid[0:h + 40, 0:w].astype(np.float32); ph = xx / w * 2 * math.pi * 1.2 - t * 6
    dy = (10 * np.sin(ph) * (xx / w)).astype(np.float32); sh = (1 + .22 * np.cos(ph) * (xx / w))[..., None]
    out = cv2.remap(f, xx, yy - 20 - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    a = cv2.remap(np.full((h, w), 255, np.uint8), xx, yy - 20 - dy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    out = np.clip(out * sh, 0, 255).astype(np.uint8)
    rgba = Image.fromarray(np.dstack([cv2.cvtColor(out, cv2.COLOR_BGR2RGB), a]))
    shadow = Image.new('RGBA', rgba.size, (0, 0, 0, 0)); shadow.putalpha(Image.fromarray((a * .45).astype(np.uint8)))
    im.alpha_composite(shadow, (int(x0 + 10), int(y0 + 14))); im.alpha_composite(rgba, (int(x0), int(y0)))
def stars_scene(tl):
    return STARS.copy()

# --- text ---
def ctext(d, y, s, f, col, a=255, sw=8, x=W / 2):
    tw = d.textlength(s, font=f); d.text((x - tw / 2 + 4, y + 6), s, font=f, fill=(0, 0, 0, int(a * .45)))
    d.text((x - tw / 2, y), s, font=f, fill=col + (a,), stroke_width=sw, stroke_fill=(10, 8, 6, a))
def build_chunks():
    C = []; cur = []
    for w in WT:
        cur.append(w)
        if w[2][-1] in '.?!:' or (w[2][-1] == ',' and len(cur) >= 3) or len(cur) >= 6: C.append(cur); cur = []
    if cur: C.append(cur)
    return C
CHUNKS = [merge_nums(c) for c in build_chunks()]; CF = FA(78)
_MD = ImageDraw.Draw(Image.new('RGB', (8, 8)))
def caption(d, t):
    ch = None
    for c in CHUNKS:
        if c[0][0] - .05 <= t <= c[-1][1] + .25: ch = c
    if not ch or t > VEND + .3: return
    vis = [w for w in ch if w[0] <= t + .04]
    if not vis: return
    words = [w[2].upper().replace("'", "'") for w in ch]
    lines = [[]];
    for i, w in enumerate(words):
        if lines[-1] and _MD.textlength(' '.join([x for _, x in lines[-1]] + [w]), font=CF) > W - 140: lines.append([])
        lines[-1].append((i, w))
    y = 610 - (len(lines) - 1) * 46        # yuqori uchdan birda — qahramon yuzini yopmaydi
    for L in lines:
        tw = _MD.textlength(' '.join(w for _, w in L), font=CF); x = W / 2 - tw / 2
        for i, w in L:
            if i < len(vis):
                col = GOLD if (clean(ch[i][2]) in YELW or any(c.isdigit() for c in w)) else WHITE
                d.text((x + 4, y + 6), w, font=CF, fill=(0, 0, 0, 110)); d.text((x, y), w, font=CF, fill=col, stroke_width=7, stroke_fill=(8, 6, 4))
            x += _MD.textlength(w + ' ', font=CF)
        y += 92
def typetag(d, t, t0, t1, l1, l2):
    if not (t0 <= t < t1): return
    n = int((t - t0) / .045); s1 = l1[:n]; s2 = l2[:max(0, n - len(l1))]; cur = '_' if int(t * 3) % 2 == 0 else ' '
    w_ = max(_MD.textlength(l1, font=FMo(30)), _MD.textlength(l2, font=FMo(20))) + 60
    d.rectangle([40, 130, 40 + w_, 230], fill=(14, 16, 20, 225)); d.rectangle([40, 130, 48, 230], fill=GOLD + (255,))
    d.text((64, 142), s1 + (cur if len(s1) < len(l1) or not s2 else ''), font=FMo(30), fill=(235, 235, 235))
    d.text((64, 188), s2 + (cur if s2 else ''), font=FMo(20), fill=GOLD)
def stamp(img, t, t0, t1, text):
    if not (t0 <= t < t1): return
    k = back((t - t0) / .3); sc = 1.6 - .6 * k; a = int(235 * clip((t - t0) / .12))
    f = FA(int(150 * sc)); lay = Image.new('RGBA', (900, 420), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    tw = ld.textlength(text, font=f); ld.rounded_rectangle([450 - tw / 2 - 40, 210 - f.size * .75, 450 + tw / 2 + 40, 210 + f.size * .75], 18, outline=(200, 30, 30, a), width=int(14 * sc))
    ld.text((450 - tw / 2, 210 - f.size * .62), text, font=f, fill=(200, 30, 30, a))
    rng = np.random.default_rng(7); arr = np.array(lay); holes = rng.random(arr.shape[:2]) < .12; arr[holes, 3] = (arr[holes, 3] * .3).astype(np.uint8)
    lay = Image.fromarray(arr).rotate(12, resample=Image.BICUBIC); img.alpha_composite(lay, (W // 2 - 450, 760))

def frame(t):
    cur = SCENES[0]; nxt = DUR
    for i, sc in enumerate(SCENES):
        if t >= sc[0]: cur = sc; nxt = SCENES[i + 1][0] if i + 1 < len(SCENES) else DUR
    tl = t - cur[0]; kind = cur[1]; pin = None
    if kind == 'flags': img = flags_scene(tl)
    elif kind == 'map': img, pin = map_scene(tl)
    elif kind == 'stars': img = stars_scene(tl)
    else: img = kenburns(kind, tl, nxt - cur[0])
    if tl < .12 and cur[0] > 0: img = cv2.addWeighted(img, clip(tl / .12), np.full_like(img, 255), 1 - clip(tl / .12), 0)   # kesishda oq chaqnash
    im = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA')
    if kind == 'flags':
        ctext(d, 230, SERIES[0], FA(70), WHITE, 255, 7); ctext(d, 320, SERIES[1], FA(150), GOLD, 255, 9)
    if kind == 'map' and tl >= T_GLOBE - .05:
        t2 = tl - T_GLOBE; a = int(255 * clip(t2 / .2)); sc = 1 + .4 * (1 - back(t2 / .35))
        wave_flag(im, t, W / 2 - 170, 230 - 30 * (1 - back(t2 / .4)), 340); d = ImageDraw.Draw(im, 'RGBA')
        ctext(d, 420 - 40 * (sc - 1), MAPCFG['country'], FA(int(130 * sc)), (230, 40, 40), a, 9)
        if pin and t2 > 1.0:
            x, y = pin; r = 14 + 6 * math.sin(tl * 6); d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 40, 40, 255), outline=WHITE + (255,), width=4)
    for t0, t1, l1, l2 in TAGS: typetag(d, t, t0, t1, l1, l2)
    for t0, t1, s, col, y in TITLES:
        if t0 <= t < t1:
            k = back((t - t0) / .35); a = int(255 * clip((t - t0) / .15)); sz = 170 if len(s) < 8 else 120
            ctext(d, y - 30 * (1 - k), s, FA(int(sz * (1.3 - .3 * k))), col, a, 10)
    for t0, s, fx, fy in LABELS:
        if t0 - .05 <= t < LABEL_END:
            a = int(255 * clip((t - t0 + .05) / .2)); k = back((t - t0 + .05) / .3); f = FA(int(44 * k + 1)); x, y = fx * W, fy * H
            tw = d.textlength(s, font=f); d.rounded_rectangle([x - tw / 2 - 16, y - 8, x + tw / 2 + 16, y + f.size + 14], 8, fill=(250, 244, 228, a))
            d.text((x - tw / 2, y - 2), s, font=f, fill=(30, 20, 10, a)); d.polygon([(x - 10, y + f.size + 13), (x + 10, y + f.size + 13), (x, y + f.size + 30)], fill=(250, 244, 228, a))
    stamp(im, t, *STAMP); d = ImageDraw.Draw(im, 'RGBA')
    if kind == 'stars':
        a = int(255 * clip(tl / .2)); ctext(d, 640, "KEYINGI QAYSI", FA(110), WHITE, a, 9); k = back(tl / .4); ctext(d, 780, "DAVLAT?", FA(int(220 * (1.2 - .2 * k))), GOLD, a, 11)
        if tl > 1.0: ctext(d, 1080, "IZOHDA YOZING  ·  @xu11as", FA(52), WHITE, int(255 * clip((tl - 1) / .3)), 6)
    elif kind not in ('flags',) and not (kind == 'map' and tl < T_GLOBE): caption(d, t)
    d.text((W - 170, H - 96), "@xu11as", font=FA(34), fill=(255, 255, 255, 200), stroke_width=3, stroke_fill=(0, 0, 0, 160))
    f = FMo(15); tw = d.textlength(SOURCE, font=f); d.text(((W - tw) / 2, H - 40), SOURCE, font=f, fill=(255, 255, 255, 150))
    return cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)

if __name__ == '__main__':
    if sys.argv[1] == '--keys': print(DUR, {k: round(v, 2) for k, v in K.items()}); sys.exit()
    if sys.argv[1] == 'stills':
        ts = [float(x) for x in sys.argv[2].split(',')]; cv2.imwrite(f'{OUT}/st.jpg', np.hstack([cv2.resize(frame(x), (360, 640)) for x in ts])); sys.exit()
    f0, f1 = int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else int(DUR * FPS)
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', sys.argv[1]], stdin=subprocess.PIPE)
    for i in range(f0, f1): p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait()
