"""Seriya qismlariga "Obuna bo'lib qo'ying! Sizdan nima ketdi?" klipini hook'dan KEYIN qo'yadi.
Ishlatish (epizod papkasida, out/voice2.wav va out/wt.json tayyor bo'lgach):
  python3 pipeline/insert_obuna.py DIR HOOK_OXIRGI_SOZ_INDEKSI
wt.json dagi keyingi so'zlar suriladi, klip so'zlari qo'shiladi, out/obuna.json = [boshi, oxiri] (film.py shu oraliqda OBUNA kartasini chizadi)."""
import sys, json, wave, os, numpy as np
D, i = sys.argv[1], int(sys.argv[2]); A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
def rd(p):
    w = wave.open(p); assert w.getframerate() == 48000 and w.getnchannels() == 1, p
    return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
wt = json.load(open(f'{D}/out/wt.json'))
assert not any('obuna' == x[2].lower() for x in wt[:i + 6]), 'klip allaqachon qo\'yilgan'
v = rd(f'{D}/out/voice2.wav'); c = rd(f'{A}/obuna.wav'); cw = json.load(open(f'{A}/obuna_wt.json')); SR = 48000
nxt = wt[i + 1][0] if i + 1 < len(wt) else len(v) / SR
t = (wt[i][1] + nxt) / 2; g = .12; ins = len(c) / SR + 2 * g
rms = lambda x: np.sqrt(np.mean(x[np.abs(x) > 300] ** 2)); c = c * min(2.5, rms(v) / rms(c) * 1.05)
z = np.zeros(int(g * SR), np.float32); k = int(t * SR); f = min(240, k)
a, b = v[:k].copy(), v[k:].copy(); a[-f:] *= np.linspace(1, 0, f); b[:f] *= np.linspace(0, 1, min(f, len(b)))
o = np.clip(np.concatenate([a, z, c, z, b]), -32767, 32767).astype(np.int16)
with wave.open(f'{D}/out/voice2.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(o.tobytes())
s0 = t + g
wt = wt[:i + 1] + [[round(x + s0, 3), round(y + s0, 3), z_] for x, y, z_ in cw] + [[round(x + ins, 3), round(y + ins, 3), w_] for x, y, w_ in wt[i + 1:]]
json.dump(wt, open(f'{D}/out/wt.json', 'w')); json.dump([round(s0, 3), round(s0 + len(c) / SR, 3)], open(f'{D}/out/obuna.json', 'w'))
print('obuna', round(s0, 2), round(s0 + len(c) / SR, 2), '| ovoz', round(len(o) / SR, 2))
