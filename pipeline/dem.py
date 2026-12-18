#!/usr/bin/env python3
"""Fetch AWS terrarium elevation matching a mosaic NAME.png/.geo -> NAME_dem.npy. usage: dem.py NAME"""
import os, sys, time, urllib.request, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
name = sys.argv[1]; z, X0, Y0 = map(int, open(name + '.geo').read().split()); M = cv2.imread(name + '.png'); nx, ny = M.shape[1] // 256, M.shape[0] // 256
C = os.environ.get('DEMC', '/tmp/dem'); os.makedirs(C, exist_ok=True)
def get(xy):
    x, y = xy; p = f'{C}/{z}_{x}_{y}.png'
    for k in range(6):
        if os.path.exists(p) and os.path.getsize(p) > 200: return
        try: urllib.request.urlretrieve(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png', p)
        except Exception: time.sleep(1 + k)
xy = [(X0 + i, Y0 + j) for j in range(ny) for i in range(nx)]
with ThreadPoolExecutor(8) as ex: list(ex.map(get, xy))
E = np.zeros((ny * 256, nx * 256), np.float32)
for x, y in xy:
    d = cv2.imread(f'{C}/{z}_{x}_{y}.png').astype(np.float32); E[(y - Y0) * 256:(y - Y0 + 1) * 256, (x - X0) * 256:(x - X0 + 1) * 256] = d[..., 2] * 256 + d[..., 1] + d[..., 0] / 256 - 32768
np.save(name + '_dem.npy', E); print(name, E.shape)
