import sys, numpy as np, wave, json
WT = json.load(open('out/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
src = open('film.py').read(); i0 = src.index('K = dict('); i1 = src.index('S = K.__getitem__'); ns = {'T': T}; exec(src[i0:i1], ns); K = ns['K']
DUR = WT[-1][1] + 2.2; END0 = WT[-1][1] + .3
SR = 48000; out = np.zeros(int((DUR + 1) * SR)); rng = np.random.default_rng(5)
def add(t, s, g):
    i = int(max(0, t) * SR); n = min(len(s), len(out) - i); out[i:i + n] += s[:n] * g
def lpf(x, a):
    from scipy.signal import lfilter
    return lfilter([a], [1, a - 1], x)
def whoosh(d=.7):
    n = int(d * SR); x = rng.standard_normal(n); y = np.convolve(x, np.ones(40) / 40, 'same')
    return y * np.sin(np.linspace(0, np.pi, n)) ** 2 / (abs(y).max() + 1e-9)
def hit():
    n = int(1.4 * SR); t = np.arange(n) / SR; f = 60 * np.exp(-t * 3) + 34
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5) + rng.standard_normal(n) * np.exp(-t * 25) * .35
def pop():
    n = int(.12 * SR); t = np.arange(n) / SR; f = 900 * np.exp(-t * 30) + 380; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 38)
def stamp():
    n = int(.5 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 90 * t) * np.exp(-t * 14) + rng.standard_normal(n) * np.exp(-t * 40) * .6
def ding():
    n = int(1.6 * SR); t = np.arange(n) / SR; return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * a for f, d, a in ((660, 3, 1), (990, 4, .5)))
def _g(t0, t1, rate=9):
    t = t0
    while t < t1:
        add(t, rng.standard_normal(300) * np.exp(-np.arange(300) / SR * 900), .25); t += rng.exponential(1 / rate)
n = len(out); tt = np.arange(n) / SR
sw = .55 + .45 * np.clip((tt - 2) / 20, 0, 1) * (1 - np.clip((tt - (DUR - 2)) / 2, 0, 1))
dr = (np.sin(2 * np.pi * 55 * tt) + .7 * np.sin(2 * np.pi * 55.4 * tt + 1) + .35 * np.sin(2 * np.pi * 82.5 * tt) + .2 * np.sin(2 * np.pi * 110.3 * tt)) * sw * (.75 + .25 * np.sin(2 * np.pi * tt / 7))
add(0, dr / abs(dr).max(), .16)
def heart():
    n = int(.9 * SR); t = np.arange(n) / SR
    b = lambda t0: np.sin(2 * np.pi * 48 * (t - t0)) * np.exp(-np.clip(t - t0, 0, None) * 18) * (t >= t0)
    return b(0) + .7 * b(.28)
def click():
    n = int(.06 * SR); t = np.arange(n) / SR; return rng.standard_normal(n) * np.exp(-t * 120)
for t0 in (0.1, 1.1, K['tosh'] - .6, K['siz'] - .6): add(t0, heart(), .7)
add(0.02, hit(), .6); [add(1.6 + i * .12, pop(), .35) for i in range(3)]; add(K['tort'] - .2, stamp(), .65); add(K['tort'] + .2, hit(), .5)
add(K['xul'] - .3, whoosh(.8), .4); _g(K['o16'] - .3, K['o16'] + .5, 12); add(K['bu'] - .2, whoosh(.5), .35); _g(K['y22'] - .2, K['y22'] + .7, 14); add(K['y22'] + 1.2, stamp(), .6)
add(K['kon'] - .3, whoosh(.8), .4); add(K['kon'], pop(), .4); add(K['kon'] + .6, pop(), .4); add(K['tez'] - .6, stamp(), .65); add(K['tez'] - .5, hit(), .45)
add(K['tosh'] - .3, whoosh(1.2), .45); add(K['ikki'] - .2, pop(), .45); add(K['nav'] - .2, pop(), .45); add(K['qash'] - .2, pop(), .45); add(K['surx'] - .2, pop(), .45); add(K['tort2'] - .2, stamp(), .65); add(K['tort2'], hit(), .5)
add(K['mil'] - .2, whoosh(1.0), .45); _g(K['s81'] - .3, K['s81'] + .5, 12); add(K['uch'] - .3, stamp(), .65); add(K['uch'] - .2, hit(), .45)
_g(K['o37'] - .2, K['o37'] + .6, 14); add(K['y75'] - .3, stamp(), .65); add(K['y75'], hit(), .5)
add(K['siz'], whoosh(.8), .35); add(K['izoh'] - .3, pop(), .5); add(K['obuna'] - .2, pop(), .5); add(END0, ding(), .35)
out = out / max(1e-9, abs(out).max()) * .8
with wave.open('out/sfx.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('sfx ok', round(DUR, 2))
