"""Get a photo ready for the site.
Usage: python3 tools/photo.py PHOTO NAME [center-x center-y zoom]     (centers from 0 to 1, for example 0.5 0.6 1.3)
Writes assets/img/c-NAME-*.webp (cropped for the cards and the project view) and assets/img/NAME-*.webp (the full photo)."""
import sys, os
from PIL import Image, ImageOps
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets/img/')


def save(im, name, sizes, q=78):
    for w in sorted({min(w, im.width) for w in sizes}): im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f'{OUT}{name}-{w}.webp', quality=q, method=6); print(f'{name}-{w}.webp')


if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    cx, cy, z = (list(map(float, sys.argv[3:6])) + [.5, .5, 1][len(sys.argv) - 3:])[:3]
    im = ImageOps.exif_transpose(Image.open(sys.argv[1])).convert('RGB'); W, H = im.size; w = min(W, H * 1.6) / z; h = w / 1.6
    x = min(max(0, cx * W - w / 2), W - w); y = min(max(0, cy * H - h / 2), H - h)
    save(im.crop((round(x), round(y), round(x + w), round(y + h))), 'c-' + sys.argv[2], [1400, 800, 480]); save(im, sys.argv[2], [1400])
