#!/usr/bin/env python3
"""Qahramon rasmidan fonni olib tashlash (bir xil och fon + doira bo'lsa): cutout.py IN.png OUT_rgba.png"""
import sys, cv2, numpy as np
im = cv2.imread(sys.argv[1]); h, w = im.shape[:2]; mask = np.zeros((h + 2, w + 2), np.uint8); fl = im.copy()
for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 5), (40, h // 2), (w - 40, h // 2)]:
    cv2.floodFill(fl, mask, seed, (255, 0, 255), (18,) * 3, (18,) * 3, cv2.FLOODFILL_FIXED_RANGE | 8)
for seed in [(70, int(h * .38)), (w - 70, int(h * .38)), (120, int(h * .25)), (w - 120, int(h * .25))]:
    if mask[seed[1] + 1, seed[0] + 1] == 0: cv2.floodFill(fl, mask, seed, (255, 0, 255), (10,) * 3, (10,) * 3, cv2.FLOODFILL_FIXED_RANGE | 8)
m = (mask[1:-1, 1:-1] == 0).astype(np.uint8) * 255; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(m); k = 1 + np.argmax(st[1:, 4]); m = np.where(lab == k, 255, 0).astype(np.uint8)
cv2.imwrite(sys.argv[2], np.dstack([im, cv2.GaussianBlur(m, (3, 3), 0)])); print('cutout ok', sys.argv[2])
