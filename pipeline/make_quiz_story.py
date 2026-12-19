#!/usr/bin/env python3
"""Interaktiv storis juftligi (SAVOL -> JAVOB) @xu11as uchun, 1080x1920 JPEG.
usage:
  make_quiz_story.py q OUT.jpg BG.png|- "SAVOL MATNI" "A variant" "B variant" ["C variant"]
  make_quiz_story.py a OUT.jpg BG.png|- "SAVOL MATNI" "A variant" "B variant" ["C variant"] --ok B --big "3,0 MLN" --note "izoh qatori" --src "Manba: ..."
Savol kartasi Instagram so'rovnomasiga o'xshaydi (variant tugmalari); javob kartasida to'g'ri variant yashil + katta raqam.
"""
import sys, textwrap, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
INT = '/usr/share/fonts/opentype/inter/'
def F(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
GOLD = (255, 200, 80); CREAM = (248, 240, 226); GREEN = (70, 200, 120); RED = (226, 70, 66); GREY = (150, 150, 158)
a = sys.argv[1:]; opt = {}
for k in ('--ok', '--big', '--note', '--src'):
    if k in a: i = a.index(k); opt[k] = a[i + 1]; a = a[:i] + a[i + 2:]
mode, out, bg, q, variants = a[0], a[1], a[2], a[3], a[4:]
# background
if bg != '-':
    im = cv2.imread(bg); h, w = im.shape[:2]; s = max(W / w, H / h); im = cv2.resize(im, (int(w * s) + 1, int(h * s) + 1))
    y0 = (im.shape[0] - H) // 2; x0 = (im.shape[1] - W) // 2; im = im[y0:y0 + H, x0:x0 + W]
    im = cv2.GaussianBlur(im, (0, 0), 3); base = (im.astype(np.float32) * .35).astype(np.uint8)
    base = Image.fromarray(cv2.cvtColor(base, cv2.COLOR_BGR2RGB))
else:
    g = np.linspace(0, 1, H)[:, None, None]; base = Image.fromarray((np.array([18, 18, 24]) * (1 - g) + np.array([40, 22, 30]) * g).repeat(W, 1).astype(np.uint8))
d = ImageDraw.Draw(base, 'RGBA')
def ctext(y, s, f, col, x=W / 2): d.text((x - d.textlength(s, font=f) / 2, y), s, font=f, fill=col)
def pill(y, s, f, bg, fg):
    tw = d.textlength(s, font=f); d.rounded_rectangle([W / 2 - tw / 2 - 30, y, W / 2 + tw / 2 + 30, y + f.size + 28], (f.size + 28) // 2, fill=bg); ctext(y + 10, s, f, fg)
ctext(110, "@xu11as · HIDDEN ORIGINS", F(30, 'SemiBold'), GREY)
pill(190, "SAVOL" if mode == 'q' else "JAVOB", F(44), GOLD, (20, 16, 10))
# question (wrapped, big)
fq = F(74); lines = textwrap.wrap(q, 20); y = 330
for ln in lines: ctext(y, ln, fq, CREAM); y += 92
y += 50
ok = opt.get('--ok', '').strip().upper()
for i, v in enumerate(variants):
    L = 'ABC'[i]; y1 = y + 150
    good = mode == 'a' and L == ok; bad = mode == 'a' and L != ok
    fill = (GREEN + (235,)) if good else ((60, 60, 66, 150) if bad else (255, 255, 255, 235))
    d.rounded_rectangle([110, y, W - 110, y1], 36, fill=fill)
    tc = (255, 255, 255) if good else ((170, 170, 176) if bad else (22, 22, 26))
    d.ellipse([140, y + 30, 230, y + 120], fill=(255, 255, 255, 255) if good else ((90, 90, 96, 255) if bad else (24, 24, 28, 255)))
    ctext(y + 44, L, F(48), GREEN if good else ((200, 200, 205) if bad else (255, 255, 255)), 185)
    d.text((265, y + 45), v, font=F(54, 'SemiBold'), fill=tc)
    if good:  # check mark
        d.line([(W - 220, y + 78), (W - 190, y + 108), (W - 140, y + 48)], fill=(255, 255, 255), width=12, joint='curve')
    y = y1 + 36
if mode == 'q':
    y += 30; ctext(y, "Javobingizni DM'ga yozing", F(48), GOLD); y += 70
    ctext(y, "javob keyingi storisda  ->", F(40, 'SemiBold'), CREAM)
    # tap hint arrow on the right edge
    d.polygon([(W - 70, H / 2 - 40), (W - 30, H / 2), (W - 70, H / 2 + 40)], fill=(255, 255, 255, 160))
else:
    if opt.get('--big'): y += 10; ctext(y, opt['--big'], F(150, 'Black'), GOLD); y += 190
    if opt.get('--note'):
        for ln in textwrap.wrap(opt['--note'], 30): ctext(y, ln, F(44, 'SemiBold'), CREAM); y += 60
    y += 30; pill(y, "Topdingizmi? To'liq video — profilda", F(38), RED, (255, 255, 255))
if opt.get('--src'): ctext(H - 110, opt['--src'], F(26, 'Medium'), GREY)
base.convert('RGB').save(out, quality=90); print('story ok', out)
