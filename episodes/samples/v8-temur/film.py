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
NUMS = [("bir ming to'rt yuz ikkinchi", "1402-"), ("bir ming to'rt yuz beshinchi", "1405-"), ("bir ming to'qqiz yuz qirq birinchi", "1941-"),
        ("o'ttiz to'rt", "34"), ("ikki kundan", "2 kundan")]   # ovozda so'z, ekranda raqam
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
K = dict(ozb=T("O'zbekistondan."), kuch=T('Kuch'), men=T('Men'), lekin=T('Lekin'), yosh=T('Yoshligida'), ottiz=T("O'ttiz"), samq=T('Samarqand'),
         bagd=T("Bag'dod,"), dam=T('Damashq'), misr=T('Misr'), b1402=T('Bir', 25), b1405=T('Bir', 30), b1941=T('Bir', 34), odam=T('Odamlar'),
         bu=T('Bu', 42), lekin2=T('Lekin', 45), shoh=T('Shohlar'), tarix=T('Tarixdagi'), keyin=T('Keyingi'))
SERIES = ("HAR XALQ TARIXIDAGI", "ENG ZO'R ODAM")
NAME = "TEMUR"
# sahnalar: (boshlanish, rasm yoki maxsus tur, zoom boshl, zoom oxir, fokus y 0..1)
SCENES = [(0, 'flags'), (K['ozb'] - .15, 'map'), (K['men'] - .1, 'img/hero.png'), (K['lekin'] - .1, 'img/mock.png'), (K['ottiz'] - .1, 'img/throne.png'),
          (K['samq'] - .1, 'img/samarqand.png'), (K['b1402'] - .1, 'img/ankara.png'), (K['b1405'] - .1, 'img/winter.png'), (K['b1941'] - .1, 'img/tomb.png'),
          (K['lekin2'] - .1, 'img/lab.png'), (K['shoh'] - .1, 'img/throne.png'), (K['tarix'] - .1, 'img/hero.png'), (K['keyin'] - .1, 'stars')]
# yozuv-mashinka teglari: (t0, t1, 1-qator, 2-qator)
TAGS = [(K['kuch'] - .3, K['men'] - .1, "SHAHRISABZ", "1336-YIL"), (K['yosh'], K['ottiz'] - .1, "SISTON, 1363", "O'Q JAROHATI"),
        (K['ottiz'], K['samq'] - .1, "BALX, 1370", "TAXTGA CHIQDI"), (K['samq'], K['b1402'] - .1, "SAMARQAND", "POYTAXT"),
        (K['b1402'], K['b1405'] - .1, "ANQARA, 1402", "USMONLILARGA QARSHI"), (K['b1405'], K['b1941'] - .1, "O'TROR, 1405", "XITOYGA YURISH"),
        (K['b1941'], K['lekin2'] - .1, "GO'RI AMIR, 1941", "QABR OCHILDI"), (K['lekin2'], K['shoh'] - .1, "TOSHKENT, 1941", "TEKSHIRUV")]
# katta sarlavhalar: (t0, t1, matn, rang, y)
TITLES = [(K['men'] - .05, K['lekin'] - .1, NAME, GOLD, 250), (K['ottiz'] + .3, K['samq'] - .1, "34 YOSHIDA", GOLD, 250),
          (K['b1402'] + .2, K['b1405'] - .1, "1402", GOLD, 250), (K['b1405'] + .2, K['b1941'] - .1, "1405", GOLD, 250),
          (K['b1941'] + .2, K['odam'] - .1, "1941", GOLD, 250), (K['odam'] + .2, K['bu'] - .1, "TEMUR LA'NATI?", (240, 240, 240), 250),
          (K['tarix'] + .1, K['keyin'] - .1, "AFSONA", GOLD, 250)]
STAMP = (K['bu'] - .05, K['lekin2'] - .1, "AFSONA")          # qizil MIF muhri
LABELS = [(K['bagd'], "BAG'DOD", .40, .50), (K['dam'], "DAMASHQ", .55, .74), (K['misr'], "MISR", .80, .64)]   # rasm ustidagi kichik yorliqlar
MAPCFG = dict(country="O'ZBEKISTON", pin=(66.83, 39.06), center0=(64.5, 41.5, 3200), center1=(66.6, 39.6, 700))
YELW = {'zo\'r', 'temurman', 'cho\'loq', 'temurlang', 'movarounnahrni', 'kichik', 'boyazidni', 'vafot', 'urush', 'la\'nati', 'afsona', 'yarador',
        'qo\'rqdi', 'to\'xtata', 'afsonaviy', 'davlat', 'adolatdadir', 'bag\'dod', 'damashq', 'misr'}
SOURCE = "Rasmlar: AI multfilm (real foto emas) · Xarita: Sentinel-2 © EOX"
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
    seq = ['uk', 'jp', 'fr', 'tr', 'uz']; i = min(len(seq) - 1, int(t / .5)); n = seq[i]
    if n not in _FL: _FL[n] = flag(n)
    img = _FL[n].copy(); silhouette(img, 1.0); return img
# --- map ---
MAPT = cv2.imread(D + 'uz.png'); mz, mX0, mY0 = map(int, open(D + 'uz.geo').read().split())
def merc_px(lon, lat):
    n = 2 ** mz * 256; la = math.radians(lat)
    return (lon + 180) / 360 * n - mX0 * 256, (1 - math.log(math.tan(la) + 1 / math.cos(la)) / math.pi) / 2 * n - mY0 * 256
def map_scene(tl):
    c0, c1 = MAPCFG['center0'], MAPCFG['center1']; u = ease(tl / 2.2)
    lon = c0[0] + (c1[0] - c0[0]) * u; lat = c0[1] + (c1[1] - c0[1]) * u; wkm = math.exp(math.log(c0[2]) + (math.log(c1[2]) - math.log(c0[2])) * u)
    cx, cy = merc_px(lon, lat); mpp = 40075016 * math.cos(math.radians(lat)) / (2 ** mz * 256); s = W / (wkm * 1000 / mpp)
    M = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
    img = cv2.warpAffine(MAPT, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    img = cv2.convertScaleAbs(img, alpha=.85, beta=-8)
    px, py = merc_px(*MAPCFG['pin']); return img, (s * px + M[0, 2], s * py + M[1, 2])
def stars_scene(tl):
    rng = np.random.default_rng(3); img = np.zeros((H, W, 3), np.uint8); img[:] = (24, 10, 6)
    for _ in range(420):
        x, y = rng.integers(0, W), rng.integers(0, H); b = int(rng.integers(90, 255) * (.7 + .3 * math.sin(tl * 3 + x)))
        cv2.circle(img, (int(x), int(y)), int(rng.integers(1, 3)), (b, b, b), -1, cv2.LINE_AA)
    return img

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
    if kind == 'map':
        a = int(255 * clip(tl / .2)); sc = 1 + .4 * (1 - back(tl / .35)); ctext(d, 300 - 40 * (sc - 1), MAPCFG['country'], FA(int(140 * sc)), (230, 40, 40), a, 9)
        if pin and tl > 1.0:
            x, y = pin; r = 14 + 6 * math.sin(tl * 6); d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 40, 40, 255), outline=WHITE + (255,), width=4)
    for t0, t1, l1, l2 in TAGS: typetag(d, t, t0, t1, l1, l2)
    for t0, t1, s, col, y in TITLES:
        if t0 <= t < t1:
            k = back((t - t0) / .35); a = int(255 * clip((t - t0) / .15)); sz = 170 if len(s) < 8 else 120
            ctext(d, y - 30 * (1 - k), s, FA(int(sz * (1.3 - .3 * k))), col, a, 10)
    for t0, s, fx, fy in LABELS:
        if t0 - .05 <= t < SCENES[[i for i, sc in enumerate(SCENES) if sc[1] == 'img/samarqand.png'][0] + 1][0]:
            a = int(255 * clip((t - t0 + .05) / .2)); k = back((t - t0 + .05) / .3); f = FA(int(44 * k + 1)); x, y = fx * W, fy * H
            tw = d.textlength(s, font=f); d.rounded_rectangle([x - tw / 2 - 16, y - 8, x + tw / 2 + 16, y + f.size + 14], 8, fill=(250, 244, 228, a))
            d.text((x - tw / 2, y - 2), s, font=f, fill=(30, 20, 10, a)); d.polygon([(x - 10, y + f.size + 13), (x + 10, y + f.size + 13), (x, y + f.size + 30)], fill=(250, 244, 228, a))
    stamp(im, t, *STAMP); d = ImageDraw.Draw(im, 'RGBA')
    if kind == 'stars':
        a = int(255 * clip(tl / .2)); ctext(d, 640, "KEYINGI QAYSI", FA(110), WHITE, a, 9); k = back(tl / .4); ctext(d, 780, "DAVLAT?", FA(int(220 * (1.2 - .2 * k))), GOLD, a, 11)
        if tl > 1.0: ctext(d, 1080, "IZOHDA YOZING  ·  @xu11as", FA(52), WHITE, int(255 * clip((tl - 1) / .3)), 6)
    elif kind != 'flags' or t > K['ozb'] - .2: caption(d, t)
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
