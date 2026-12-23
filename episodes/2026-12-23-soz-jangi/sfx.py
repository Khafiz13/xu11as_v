import numpy as np, wave, json, re
src = open('film.py').read()
WT = json.load(open('out/wt.json'))
ns = {"json": json, "OUT": "out"}; exec(src[src.index("WT = json.load"):src.index("SOURCE =")], ns); 
exec("BLUE=0;FLAGDIR=0;ORANGE=0\n" + src[src.index("K = dict("):src.index("REND =")], ns)
K = ns['K']; ROUNDS = ns['ROUNDS']; DUR = ns['DUR']; END0 = ns['END0']
SR = 48000; out = np.zeros(int((DUR + 1) * SR)); rng = np.random.default_rng(7)
def add(t, s, g):
    i = int(max(0, t) * SR); n = min(len(s), len(out) - i); out[i:i + n] += s[:n] * g
def whoosh(d=.7):
    n = int(d * SR); x = rng.standard_normal(n); y = np.convolve(x, np.ones(40) / 40, 'same'); return y * np.sin(np.linspace(0, np.pi, n)) ** 2 / (abs(y).max() + 1e-9)
def hit():
    n = int(1.4 * SR); t = np.arange(n) / SR; f = 60 * np.exp(-t * 3) + 34
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5) + rng.standard_normal(n) * np.exp(-t * 25) * .35
def pop():
    n = int(.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 30) + 380; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38)
def gong():
    n = int(2.5 * SR); t = np.arange(n) / SR
    return sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * dd) for f, a, dd in ((180, 1, 1.6), (271, .6, 2), (396, .45, 2.6), (523, .3, 3.2), (812, .2, 4))) * (1 - np.exp(-t * 400))
def ding():
    n = int(1.6 * SR); t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((660, 3, 1), (990, 4, .5)))
def heart():
    n = int(.9 * SR); t = np.arange(n) / SR; b = lambda t0: np.sin(2 * np.pi * 48 * (t - t0)) * np.exp(-np.clip(t - t0, 0, None) * 18) * (t >= t0); return b(0) + .7 * b(.28)
n = len(out); tt = np.arange(n) / SR
dr = (np.sin(2 * np.pi * 55 * tt) + .7 * np.sin(2 * np.pi * 55.4 * tt + 1) + .35 * np.sin(2 * np.pi * 82.5 * tt)) * (.6 + .4 * np.sin(2 * np.pi * tt / 7))
add(0, dr / abs(dr).max(), .14)
add(0.02, hit(), .7); add(0.1, heart(), .7); add(K['jav'] - .1, hit(), .55); add(K['bu'] - .2, whoosh(.8), .45); add(K['bu'] + .1, hit(), .6)
for r in ROUNDS:
    add(r[0], gong(), .55)
    for ts, *_ in r[3]: add(ts - .1, whoosh(.6), .35); add(ts + .45, hit(), .45); add(ts, pop(), .4)
add(K['siz'] - .2, whoosh(.9), .4); add(K['siz'] + .8, pop(), .5); add(K['q'], whoosh(.8), .35); add(K['izoh'], pop(), .5); add(END0, ding(), .35)
out = out / max(1e-9, abs(out).max()) * .8
with wave.open('out/sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('sfx ok', DUR)
