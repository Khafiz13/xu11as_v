#!/usr/bin/env python3
"""Hidden Origins — «Nega vodiy qizlari toshkentliklardan 1,5 yil oldin kelin bo'ladi?» — dark map, region zoom + lift, rank countdown."""
import sys, os, json, math, subprocess
sys.path.insert(0, '/home/claude/s10')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from s10 import W, H, text_img, paste, popS, ss, seg, hexc
from styles_map import Mosaic, grade_explainer, txf, tyf

OUT = '/home/claude/ho13/out'; FPS = 30
WT = json.load(open(f'{OUT}/wt.json'))
def clean(s): return s.strip('.,?!:"—…').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == word.lower(): return x[0]
    raise KeyError(word)
VEND = WT[-1][1]; DUR = round(VEND + 2.0, 2); END0 = VEND + .25
K = dict(xul=T('Xullas'), bir=T('Bir', 11), ts=T('Toshkent', 11.5), tv=T('Toshkent', 14), sir=T('Sirdaryo'), xor=T('Xorazm'), nav=T('Navoiy'),
         ikki=T('Ikki', 21), surx=T('Surxondaryo'), jiz=T('Jizzax'), qash=T('Qashqadaryo'), bux=T('Buxoro'), resp=T('Respublika'),
         uch=T('Uch', 31), endi=T('Endi'), sam=T('Samarqand'), anj=T('Andijon'), birinchi=T('Birinchi', 37), nam=T('Namangan'), far=T("Farg'ona"),
         qq=T("Qoraqalpog'iston"), besh=T('besh', 43), yani=T("Ya'ni"), buni=T('Buni'), siz=T('Sizning'), izoh=T('Izohda'))

A1 = json.load(open('/home/claude/s10/geo/uzb_adm1.geojson'))['features']
GJ = json.load(open('/home/claude/s10/geo/countries.geojson'))['features']
def rings_of(g):
    polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    return [np.array(p[0]) for p in polys]
REG = {}
for f in A1:
    p = f['properties']; n = p['name']
    if n == 'Tashkent': n = 'TashCity' if p['latitude'] > 41.3 else 'Tashkent'
    REG[n] = dict(rings=rings_of(f['geometry']), c=(p['longitude'], p['latitude']))
REG['TashCity']['c'] = (69.27, 41.31)
UZB = [r for f in GJ if f['properties']['ADM0_A3'] == 'UZB' for r in rings_of(f['geometry'])]

# groups: keys, uz name, value (age), rank label, time
G = [(['TashCity'], 'TOSHKENT SH.', 23.1, '14', K['ts']), (['Tashkent', 'Sirdaryo'], 'TOSHKENT VIL. · SIRDARYO', 23.0, '12', K['tv']),
     (['Khorezm'], 'XORAZM', 22.9, '11', K['xor']), (['Navoi'], 'NAVOIY', 22.8, '10', K['nav']),
     (['Surkhandarya', 'Jizzakh'], 'SURXONDARYO · JIZZAX', 22.7, '8', K['surx']), (['Kashkadarya', 'Bukhoro'], 'QASHQADARYO · BUXORO', 22.6, '6', K['qash']),
     (['Samarkand'], 'SAMARQAND', 21.8, '5', K['sam']), (['Andijon'], 'ANDIJON', 21.6, '4', K['anj']),
     (['Namangan'], 'NAMANGAN', 21.5, '1', K['nam']), (['Ferghana'], "FARG'ONA", 21.5, '1', K['far']), (['Karakalpakstan'], "QORAQALPOG'ISTON", 21.5, '1', K['qq'])]
VAL = {k: g[2] for g in G for k in g[0]}; T0 = {k: g[4] for g in G for k in g[0]}
TOP = G[-3:]
def colv(v):
    stops = [(21.5, (255, 214, 90)), (21.8, (246, 168, 64)), (22.6, (232, 112, 56)), (22.9, (210, 72, 62)), (23.1, (176, 46, 72))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if v <= b: u = max(0, (v - a) / (b - a)); return tuple(int(ca[i] + (cb[i] - ca[i]) * u) for i in range(3))
    return stops[-1][1]
def fmt(v): return f"{v:.1f}".replace('.', ',')

def bbox(keys):
    pts = np.concatenate([r for k in keys for r in REG[k]['rings']]); return pts[:, 0].min(), pts[:, 1].min(), pts[:, 0].max(), pts[:, 1].max()
def fit(keys, wpx=700, hpx=640, zmin=5.85, zmax=7.6):
    x0, y0, x1, y1 = bbox(keys); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    zw = math.log2(wpx * 360 / (256 * max(.3, x1 - x0))); zh = math.log2(hpx * 360 / (256 * max(.3, y1 - y0) / math.cos(math.radians(cy))))
    return (cx, cy - .1, max(zmin, min(zmax, zw, zh)))
def center(keys):
    x0, y0, x1, y1 = bbox(keys); return ((x0 + x1) / 2, (y0 + y1) / 2) if len(keys) > 1 else REG[keys[0]]['c']
UZV = (64.3, 41.4, 6.15)
HOOKV = fit(['TashCity', 'Tashkent', 'Ferghana', 'Namangan', 'Andijon'], zmax=7.0)
VOD = fit(['Namangan', 'Ferghana', 'Andijon'])
CAMK = [(0, HOOKV), (K['xul'] - .2, HOOKV), (K['xul'] + .4, UZV), (K['bir'] + .3, UZV),
        (K['ts'] + .05, (69.27, 41.25, 7.9)), (K['tv'] + .05, fit(['Tashkent', 'Sirdaryo'])), (K['xor'] + .05, fit(['Khorezm'])),
        (K['nav'] + .05, fit(['Navoi'])), (K['surx'] + .05, fit(['Surkhandarya', 'Jizzakh'])), (K['qash'] + .05, fit(['Kashkadarya', 'Bukhoro'])),
        (K['resp'] + .1, UZV), (K['sam'] + .05, fit(['Samarkand'])), (K['anj'] + .05, fit(['Andijon'])), (K['nam'] + .05, VOD), (K['far'] + .05, VOD),
        (K['qq'] + .05, fit(['Karakalpakstan'], zmin=5.6)), (K['yani'] + .1, UZV), (DUR, (64.3, 41.3, 6.05))]
def ease(u): return u * u * (3 - 2 * u)
def cam(t):
    for (t0, a), (t1, b) in zip(CAMK, CAMK[1:]):
        if t0 <= t <= t1:
            m = min(.8, t1 - t0); u = ease(min(1, max(0, (t - (t1 - m)) / m))); return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))
    return CAMK[-1][1]
CY = H / 2 - 60
def P(lon, lat, c): z = c[2]; return (W / 2 + txf(lon, z) - txf(c[0], z), CY + tyf(lat, z) - tyf(c[1], z))

# subtitles: "yigirma ikki butun to'qqiz" -> "22,9"
DIG = {'bir': 1, 'ikki': 2, 'uch': 3, "to'rt": 4, 'besh': 5, 'olti': 6, 'yetti': 7, 'sakkiz': 8, "to'qqiz": 9}
def build_subs():
    out = []; i = 0
    while i < len(WT):
        s = [clean(x[2]) for x in WT[i:i + 4]] + [''] * 4; w = WT[i]
        if s[0] == 'yigirma' and s[1] in DIG:
            if s[2] == 'butun' and s[3] in DIG:
                j = i + 3; txt = f"{20 + DIG[s[1]]},{DIG[s[3]]}"
            else: j = i + 1; txt = f"{20 + DIG[s[1]]}"
            tail = WT[j][2][len(WT[j][2].rstrip('.!:,')):]
            out.append([w[0], WT[j][1], txt + tail]); i = j + 1; continue
        if s[:3] == ['bir', 'yarim', 'yil']: out.append([w[0], WT[i + 1][1], '1,5']); i += 2; continue
        out.append(list(w)); i += 1
    lines, cur = [], []
    for w in out:
        cur.append(w)
        if len(cur) >= 3 or sum(len(x[2]) for x in cur) > 20 or w[2][-1] in '.?!:,': lines.append(cur); cur = []
    if cur: lines.append(cur)
    return lines
SUBS = build_subs()
def is_key(s): return any(ch.isdigit() for ch in s) or clean(s) in ("qoraqalpog'iston", 'vodiy', 'vodiydan', 'teng')

COL_TXT = '#FFF4DE'
class Film:
    def __init__(self):
        self.src = {n: Mosaic(n, grade_explainer) for n in ('wide2', 'uz7')}
        yy = np.linspace(-1, 1, H)[:, None]; xx = np.linspace(-1, 1, W)[None, :]
        vig = (1 - .42 * (xx ** 2 * .8 + yy ** 2 * .45)).astype(np.float32)
        top = np.clip(1 - np.arange(H) / 520, 0, 1)[:, None] * .6; bot = np.clip((np.arange(H) - 1400) / 420, 0, 1)[:, None] * .7
        self.shade = (vig * (1 - top) * (1 - bot))[..., None]
    def base(self, c):
        out = np.zeros((H, W, 3), np.float32) + np.array([6, 9, 16], np.float32)
        for n, za, zb in (('wide2', 0, 1), ('uz7', 5.3, 5.8)):
            al = 1 if n == 'wide2' else ss((c[2] - za) / (zb - za))
            if al <= 0: continue
            yy = tyf(c[1], c[2]) + (H / 2 - CY); n_ = math.pi - 2 * math.pi * yy / (2 ** c[2] * 256); lat2 = math.degrees(math.atan(math.sinh(n_)))
            im, a = self.src[n].view(c[0], lat2, c[2]); a = (a * al)[..., None]
            out = out * (1 - a) + im * a
        return out * self.shade * .85
    def pts(self, key, c, dy=0): return [[(x, y + dy) for x, y in (P(lo, la, c) for lo, la in ring)] for ring in REG[key]['rings']]
    def lifted(self, t):
        if t < K['bir'] or t >= K['buni']: return []
        if t >= K['yani']: return TOP
        if t >= K['nam']: return [g for g in TOP if t >= g[4] - .05]
        if K['resp'] <= t < K['sam'] - .05: return []
        cur = [g for g in G if t >= g[4] - .05]
        return cur[-1:] if cur else []
    def glow_add(self, fr, lay, blur, k):
        g = lay.filter(ImageFilter.GaussianBlur(blur)); a = np.asarray(fr).astype(np.float32); ga = np.asarray(g).astype(np.float32)
        a[..., :3] += ga[..., :3] * (ga[..., 3:] / 255) * k; fr = Image.fromarray(a.clip(0, 255).astype(np.uint8)); fr.alpha_composite(lay); return fr
    def frame(self, t):
        c = cam(t); fr = Image.fromarray(self.base(c).clip(0, 255).astype(np.uint8)).convert('RGBA')
        lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
        for ring in UZB:
            p = [P(lo, la, c) for lo, la in ring]; d.line(p + [p[0]], fill=(255, 226, 168, 200), width=3)
        hook = t < K['bir']; LG = self.lifted(t); LK = {k for g in LG for k in g[0]}
        for key in REG:
            if key not in VAL: continue
            lit = t >= T0[key] - .05 or (hook and key in ('TashCity', 'Namangan', 'Ferghana'))
            for p in self.pts(key, c):
                if lit and key not in LK:
                    a = 200 if hook else (120 if LG else 165)
                    d.polygon(p, fill=colv(VAL[key]) + (a,)); d.line(p + [p[0]], fill=(255, 255, 255, 150), width=2)
                else: d.line(p + [p[0]], fill=(255, 255, 255, 60), width=1)
        fr = self.glow_add(fr, lay, 8, .45)
        # lifted regions: shadow + lift + glow
        if LG:
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
            top = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(top)
            for keys, nm, v, rk, t0 in LG:
                k = ss((t - t0 + .05) / .35); lift = -22 * k
                for key in keys:
                    for p in self.pts(key, c, 14): ds.polygon(p, fill=(0, 0, 0, int(190 * k)))
                    for p in self.pts(key, c, lift): dt.polygon(p, fill=colv(v) + (int(235 * k),)); dt.line(p + [p[0]], fill=(255, 255, 255, int(255 * k)), width=5)
            fr.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); fr = self.glow_add(fr, top, 18, .55)
            if t < K['yani']:
                keys, nm, v, rk, t0 = LG[-1]; x, y = P(*center(keys), c); y -= 22
                if keys == ['TashCity']: x, y = W / 2, CY - 40
                x = min(max(x, 260), W - 260); y = min(max(y, 480), 1180)
                gold = rk == '1'
                big = text_img(fmt(v) + ' YOSH', 'Inter', 104 if gold else 92, '#FFE08A' if gold else '#FFFFFF', 800, stroke=6, scol='#111111')
                paste(fr, big, x, y - 10, ss((t - t0) / .25), popS(t - t0, 16, .55), 0, 'c')
                paste(fr, text_img(nm, 'Inter', 40, '#111111', 800, box=COL_TXT, pad=(18, 8)), x, y + 80, ss((t - t0 - .1) / .25), popS(t - t0 - .1), 0, 'c')
                rlab = '#1' if gold else (f'#{rk}' if len(keys) == 1 else f'#{rk}–{int(rk) + 1}')
                rc = text_img(rlab, 'Inter', 120 if len(rlab) < 4 else 96, '#FFE08A' if gold else '#FFFFFF', 800, stroke=6, scol='#111111')
                tr = TOP[0][4] if gold else t0
                paste(fr, rc, 150, 1330, ss((t - tr) / .2), popS(t - tr, 15, .5), 0, 'c')
        # hook: Toshkent shahri vs vodiy
        if hook:
            a = 1 - ss((t - K['xul'] + .1) / .3)
            for key, dl in (('TashCity', .2), ('Namangan', .5), ('Ferghana', .65)):
                x, y = P(*REG[key]['c'], c); v = VAL[key]
                if key == 'TashCity': y -= 30
                paste(fr, text_img(fmt(v), 'Inter', 70, '#FFE08A' if v < 22 else '#FFFFFF', 800, stroke=5, scol='#111111'), x, y, a, popS(t - dl), 0, 'c')
            for key, lab in (('TashCity', 'TOSHKENT SH.'), ('Namangan', 'VODIY')):
                x, y = P(*REG[key]['c'], c); y += 70 if key == 'TashCity' else 80
                paste(fr, text_img(lab, 'Inter', 34, '#111111', 800, box=COL_TXT, pad=(14, 6)), x, y - (30 if key == 'TashCity' else 0), a, popS(t - .6), 0, 'c')
            if t > K['xul'] - 1.6:
                paste(fr, text_img('−1,6 YIL', 'Inter', 100, '#FFE08A', 800, stroke=6, scol='#111111'), W / 2, 1270, a * ss((t - K['xul'] + 1.6) / .3), popS(t - K['xul'] + 1.6), 0, 'c')
        # average + drop
        if K['resp'] <= t < K['sam'] - .05:
            paste(fr, text_img("O'RTACHA: 22,3 YOSH", 'Inter', 76, '#FFFFFF', 800, stroke=5, scol='#111111'), W / 2, 1200, ss((t - K['resp']) / .3), popS(t - K['resp']), 0, 'c')
            if t >= K['endi'] - .1:
                paste(fr, text_img('↓ KESKIN TUSHISH', 'Inter', 46, '#111111', 800, box='#FFD35A', pad=(22, 10)), W / 2, 1300, ss((t - K['endi'] + .1) / .25), popS(t - K['endi'] + .1), 0, 'c')
        if K['sam'] <= t < K['anj'] - .05:
            paste(fr, text_img('22,6 → 21,8  (−0,8)', 'Inter', 44, '#111111', 800, box='#FFD35A', pad=(22, 10)), W / 2 + 80, 1330, ss((t - K['sam'] - .4) / .25), popS(t - K['sam'] - .4), 0, 'c')
        # #1: three regions; QQ far from the valley
        if t >= K['nam'] - .05 and t < K['buni']:
            for keys, nm, v, rk, t0 in TOP:
                if t < t0 - .05 or (t < K['yani'] and keys == LG[-1][0]): continue
                x, y = P(*REG[keys[0]]['c'], c); y -= 22
                if not (60 < x < W - 60 and 420 < y < 1250): continue
                paste(fr, text_img(nm, 'Inter', 30, '#111111', 800, box='#FFD35A', pad=(12, 6)), x, y, ss((t - t0 - .3) / .25), 1, 0, 'c')
        if K['yani'] <= t < K['buni']:
            ax, ay = P(*REG['Karakalpakstan']['c'], c); bx, by = P(*center(['Namangan', 'Ferghana']), c); ay -= 22; by -= 22
            u = ss((t - K['yani'] - .3) / 1.0); dd = ImageDraw.Draw(fr); n = 26
            for i in range(n):
                if i % 2: continue
                s0, s1 = i / n, (i + 1) / n
                if s0 > u: break
                s1 = min(s1, u); arc = lambda s: (ax + (bx - ax) * s, ay + (by - ay) * s - 120 * math.sin(math.pi * s))
                dd.line([arc(s0), arc(s1)], fill=(255, 224, 138, 255), width=7)
            paste(fr, text_img('21,5 = 21,5', 'Inter', 96, '#FFE08A', 800, stroke=6, scol='#111111'), W / 2, 1250, ss((t - K['yani'] - .9) / .3), popS(t - K['yani'] - .9), 0, 'c')
        self.headline(fr, t); self.subs(fr, t)
        if t >= END0:
            fr.alpha_composite(Image.new('RGBA', (W, H), (6, 9, 16, int(180 * ss((t - END0) / .3))))); a = ss((t - END0) / .3)
            paste(fr, text_img('HIDDEN ORIGINS', 'Inter', 30, '#FFC86B', 700, track=6), W / 2, 560, a, 1, 0, 'tc')
            paste(fr, text_img('@xu11as', 'Inter', 120, '#FFF4DE', 800), W / 2, 620, a, 1, 0, 'tc')
            paste(fr, text_img('SIZNING VILOYATINGIZDA-CHI?', 'Inter', 54, '#FFE08A', 800), W / 2, 820, ss((t - END0 - .1) / .3), 1, 0, 'tc')
            paste(fr, text_img('IZOHDA YOZING ↓', 'Inter', 44, '#FFF4DE', 800, track=3), W / 2, 920, ss((t - END0 - .3) / .3), 1, 0, 'tc')
        paste(fr, text_img("Manba: Davlat statistika qo'mitasi · 2022 · qizlarning ilk nikohdagi o'rtacha yoshi", 'Inter', 18, '#9AA3B0', 500), 70, 1872)
        paste(fr, text_img('@xu11as', 'Inter', 26, '#C9D1DB', 700), W - 70, 1826, .85, 1, 0, 'tr')
        return fr
    def headline(self, fr, t):
        if t >= END0: return
        HL = [(0, 'NEGA VODIY QIZLARI', "1,5 YIL OLDIN KELIN BO'LADI?"), (K['xul'] - .1, 'QIZLARNING ILK NIKOH YOSHI', 'RASMIY STATISTIKA · 2022'),
              (K['bir'] - .1, '1 · ENG KATTA YOSH', None), (K['ikki'] - .1, "2 · O'RTADAGILAR", None), (K['uch'] - .1, '3 · ENG YOSH KELINLAR', None),
              (K['birinchi'] - .1, "1-O'RIN — UCHTA HUDUD", None), (K['yani'] - .1, 'VODIYDAN ENG UZOQ HUDUD', 'VODIY BILAN TENG!'),
              (K['buni'] - .1, "DO'STINGIZGA YUBORING", 'BOSHQA VILOYATDAGI'), (K['siz'] - .1, 'SIZNING VILOYATINGIZDA?', 'IZOHDA YOZING ↓')]
        cur = [h for h in HL if t >= h[0]][-1]; t0 = cur[0]; a = ss((t - t0) / .25)
        paste(fr, text_img(cur[1], 'Inter', 66 if len(cur[1]) < 24 else 54, '#FFF4DE', 800, shadow='#000000'), W / 2, 250 + (1 - a) * 14, a, 1, 0, 'tc')
        if cur[2]: paste(fr, text_img(cur[2], 'Inter', 50 if t0 in (0, K['yani'] - .1) else 32, '#FFC86B', 800 if t0 in (0, K['yani'] - .1) else 700, shadow='#000000', track=0 if t0 in (0, K['yani'] - .1) else 2), W / 2, 338, ss((t - t0 - .15) / .3), 1, 0, 'tc')
    def subs(self, fr, t):
        if t >= END0: return
        line = None
        for L in SUBS:
            if L[0][0] - .05 <= t <= L[-1][1] + .25: line = L
        if not line: return
        ims = []
        for w in line:
            on = w[0] - .03 <= t; col = '#FFC86B' if (is_key(w[2]) and on) else ('#FFFFFF' if on else '#8E96A3')
            ims.append(text_img(w[2], 'Inter', 60, col, 800, stroke=5, scol='#0B0E14'))
        tw = sum(i.width for i in ims) + 18 * (len(ims) - 1); hh = max(i.height for i in ims)
        L = Image.new('RGBA', (tw, hh), (0, 0, 0, 0)); x = 0
        for im in ims: L.alpha_composite(im, (x, (hh - im.height) // 2)); x += im.width + 18
        paste(fr, L, W / 2, 1460, 1, popS(t - line[0][0], 18, .35) * min(1, 980 / tw), 0, 'c')

def render(stills=None):
    F = Film()
    if stills:
        for t in stills: F.frame(t).convert('RGB').save(f'{OUT}/st_{t}.jpg', quality=88)
        return
    n = int(DUR * FPS); f0 = int(os.environ.get('F0', 0)); f1 = int(os.environ.get('F1', n)); tmp = os.environ.get('VOUT', f'{OUT}/video.mp4')
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', tmp + '.part.mp4'], stdin=subprocess.PIPE)
    for f in range(f0, min(f1, n)): p.stdin.write(F.frame(f / FPS).convert('RGB').tobytes())
    p.stdin.close(); p.wait()
    if p.returncode == 0: os.replace(tmp + '.part.mp4', tmp); print('video ok', f0, f1)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--keys':
        print({k: round(v, 2) for k, v in K.items()}, DUR); print([' '.join(w[2] for w in L) for L in SUBS]); sys.exit()
    st = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 and sys.argv[1] == '--still' else None
    render(st)
