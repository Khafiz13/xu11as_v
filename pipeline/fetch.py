import math, os, sys, urllib.request, numpy as np, cv2, time
from concurrent.futures import ThreadPoolExecutor
def tile(z, lon, lat):
    r = math.radians(lat); n = 2 ** z
    return int((lon + 180) / 360 * n), int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n)
def mosaic(name, z, lo0, lo1, la0, la1):
    x0, y0 = tile(z, lo0, la1); x1, y1 = tile(z, lo1, la0); os.makedirs(os.environ.get('TILES','/tmp/tiles'), exist_ok=True)
    def get(xy):
        x, y = xy; p = os.path.join(os.environ.get('TILES','/tmp/tiles'), f'{z}_{x}_{y}.jpg')
        for k in range(6):
            if os.path.exists(p) and os.path.getsize(p) > 500: return
            try: urllib.request.urlretrieve(f'https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2024_3857/default/g/{z}/{y}/{x}.jpg', p)
            except Exception: time.sleep(1 + k)
    xy = [(x, y) for y in range(y0, y1 + 1) for x in range(x0, x1 + 1)]
    with ThreadPoolExecutor(8) as ex: list(ex.map(get, xy))
    M = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256, 3), np.uint8)
    for x, y in xy: M[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = cv2.imread(os.path.join(os.environ.get('TILES','/tmp/tiles'), f'{z}_{x}_{y}.jpg'))
    cv2.imwrite(f'{name}.png', M); open(f'{name}.geo', 'w').write(f'{z} {x0} {y0}'); print(name, M.shape)

