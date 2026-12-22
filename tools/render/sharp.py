"""Finished zoom frames (from zoom.py) -> transparent WebP in assets/spin: z00, z02 ... z38, and zo00 for the board fully apart."""
import os, re, sys
from PIL import Image; import numpy as np
F = '/home/claude/v5/frz/'; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/spin/')
def soft(im, m=.2):       # same edge fade as frames.py, so the sharp picture lands exactly on the small one
    a = np.asarray(im).copy(); h, w = a.shape[:2]; k = int(w * m); x = np.clip(np.minimum(np.arange(w), np.arange(w)[::-1]) / k, 0, 1); y = np.clip(np.minimum(np.arange(h), np.arange(h)[::-1]) / k, 0, 1); g = np.outer(y, x); g = g * g * (3 - 2 * g)
    al = a[..., 3].astype(float); a[..., 3] = np.where(al > 235, al, np.maximum(0, (al - 10) * g * 1.06)); return Image.fromarray(a)
tot = 0
for f in sorted(os.listdir(F)):
    if not re.fullmatch(r'z(\d\d|o)\.png', f): continue
    d = O + (f[:-4] if f != 'zo.png' else 'zo00') + '.webp'
    if not os.path.exists(d) or os.path.getmtime(d) < os.path.getmtime(F + f): soft(Image.open(F + f).convert('RGBA')).save(d, quality=76, method=5, alpha_quality=90)
    tot += os.path.getsize(d); print(os.path.basename(d), os.path.getsize(d) // 1024, 'KB')
print('total', tot // 1024, 'KB')
