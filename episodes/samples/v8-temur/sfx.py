import sys, numpy as np, wave, json
WT = json.load(open('out/wt.json'))
def clean(s): return s.replace('’', "'").strip('.,?!:"').lower()
def T(word, after=0):
    for x in WT:
        if x[0] >= after - 1e-6 and clean(x[2]) == clean(word): return x[0]
DUR = WT[-1][1] + 1.8; END0 = WT[-1][1] + .3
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
import importlib.util, sys as _s
_s.argv=['x','--none']
spec=importlib.util.spec_from_file_location('film','film.py'); film=importlib.util.module_from_spec(spec)
try: spec.loader.exec_module(film)
except SystemExit: pass
K=film.K; DUR=film.DUR; SR=48000; out=np.zeros(int((DUR+1)*SR))
def tick():
    n=int(.03*SR); return rng.standard_normal(n)*np.exp(-np.arange(n)/SR*300)
# music bed: soft minor pad + pulse
t=np.arange(len(out))/SR; bed=np.zeros_like(t)
for f,a in ((110,1),(130.8,.7),(164.8,.6),(220,.3)): bed+=a*np.sin(2*np.pi*f*t)*(0.6+0.4*np.sin(2*np.pi*.25*t))
bed+=.35*np.sin(2*np.pi*55*t)*np.exp(-((t%0.5))*9)
bed*=np.clip(t/1.5,0,1)*np.clip((DUR-t)/1.5,0,1); out+=bed/abs(bed).max()*.10
for sc in film.SCENES[1:]: add(sc[0]-.25, whoosh(.5), .5)
for t0,t1,s_,c,y in film.TITLES: add(t0, pop(), .6); add(t0, hit(), .25)
for t0,t1,l1,l2 in film.TAGS:
    for k in range(len(l1)+len(l2)): add(t0+k*.045, tick(), .25)
add(film.STAMP[0], stamp(), .9); add(film.STAMP[0], hit(), .4)
for t0,s_,fx,fy in film.LABELS: add(t0, pop(), .5)
add(0.0, hit(), .6)
for k in range(5): add(k*.5, whoosh(.3), .25)
add(K['keyin'], ding(), .45); add(K['tarix'], ding(), .3)
out=out/max(1e-9,abs(out).max())*.8
with wave.open('out/sfx.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('sfx ok',DUR)
