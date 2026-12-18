#!/usr/bin/env python3
"""'Kun fakti' story card for @xu11as (1080x1920 JPEG).
usage: make_story.py OUT.jpg BG.png|- "KICKER" "BIG NUMBER" "line 1" ["line 2" ...] --src "Manba: ..."
BG: a satellite mosaic png (darkened + cropped) or '-' for plain dark gradient.
"""
import sys, cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
W, H = 1080, 1920
INT = '/usr/share/fonts/opentype/inter/'
def F(n, w='Bold'): return ImageFont.truetype(f'{INT}Inter-{w}.otf', n)
GOLD = (255, 196, 70); CREAM = (246, 238, 224)
args = sys.argv[1:]; src = ''
if '--src' in args: i = args.index('--src'); src = args[i + 1]; args = args[:i] + args[i + 2:]
out, bg, kicker, big, lines = args[0], args[1], args[2], args[3], args[4:]
if bg != '-':
    m = cv2.imread(bg); h, w = m.shape[:2]; s = max(W / w, H / h); m = cv2.resize(m, (int(w * s) + 1, int(h * s) + 1))
    y0 = (m.shape[0] - H) // 2; x0 = (m.shape[1] - W) // 2; m = m[y0:y0 + H, x0:x0 + W]
    hsv = cv2.cvtColor(m, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= .5
    m = cv2.convertScaleAbs(cv2.cvtColor(np.clip(hsv, 0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR), alpha=.45)
else:
    g = np.linspace(0, 1, H)[:, None, None]; m = (np.array((30, 22, 16)) * (1 - g) + np.array((12, 10, 8)) * g).astype(np.uint8); m = np.repeat(m, W, 1)
im = Image.fromarray(cv2.cvtColor(m, cv2.COLOR_BGR2RGB)).convert('RGBA'); d = ImageDraw.Draw(im, 'RGBA')
d.rectangle([60, 300, 140, 308], fill=GOLD)
d.text((60, 330), "KUN FAKTI", font=F(40, 'ExtraBold'), fill=GOLD)
d.text((60, 385), kicker, font=F(34, 'SemiBold'), fill=CREAM + (220,))
fb = F(170, 'Black')
while d.textlength(big, font=fb) > W - 120: fb = F(fb.size - 6, 'Black')
d.text((60, 520), big, font=fb, fill=GOLD, stroke_width=4, stroke_fill=(10, 10, 14))
y = 520 + fb.size + 70; f = F(58, 'ExtraBold')
for ln in lines:
    words, cur = ln.split(), ''
    for wd in words:
        tt = (cur + ' ' + wd).strip()
        if d.textlength(tt, font=f) > W - 120 and cur: d.text((60, y), cur, font=f, fill=CREAM); y += 78; cur = wd
        else: cur = tt
    d.text((60, y), cur, font=f, fill=CREAM); y += 100
d.rounded_rectangle([60, 1580, W - 60, 1680], 18, fill=(16, 28, 50, 235), outline=GOLD + (255,), width=3)
d.text((W / 2 - d.textlength("Ko'proq — profildagi videolarda", font=F(38, 'ExtraBold')) / 2, 1608), "Ko'proq — profildagi videolarda", font=F(38, 'ExtraBold'), fill=CREAM)
if src: d.text((60, 1760), src, font=F(24, 'Medium'), fill=(255, 255, 255, 160))
d.text((W - 230, 1800), "@xu11as", font=F(40, 'ExtraBold'), fill=(255, 255, 255, 230))
im.convert('RGB').save(out, quality=90)
print(out)
