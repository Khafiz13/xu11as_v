#!/usr/bin/env python3
"""Wikimedia Commons'dan bayroq PNG (Public domain): get_flag.py "Uzbekistan" OUT.png [kenglik=320]
Nom — Commons fayl nomidagi qism: Flag_of_<Nom>.svg (masalan "the_United_States", "South_Korea", "Russia")."""
import sys, hashlib, subprocess
name = sys.argv[1].replace(' ', '_'); out = sys.argv[2]; w = sys.argv[3] if len(sys.argv) > 3 else '330'
fn = f'Flag_of_{name}.svg'; h = hashlib.md5(fn.encode()).hexdigest()
url = f'https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{fn}/{w}px-{fn}.png'
import time
for k in range(5):   # 429 (rate limit) bo'lsa kutib qayta urinadi
    r = subprocess.run(['curl', '-s', '-A', 'xu11as-bot/1.0 (https://github.com/Khafiz13/xu11as_v; bot@xu11as.local)', '-o', out, '-w', '%{http_code}', url], capture_output=True, text=True)
    if r.stdout == '200': break
    time.sleep(4 * (k + 1))
print(r.stdout, out); sys.exit(0 if r.stdout == '200' else 1)
