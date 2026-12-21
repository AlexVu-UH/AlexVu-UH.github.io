"""Make web copies of a photo. Usage: python3 tools/photo.py ~/Pictures/board.jpg board
Writes assets/img/board-700.webp and assets/img/board-1400.webp."""
import pathlib, sys
from PIL import Image, ImageOps

src, name = sys.argv[1], sys.argv[2]
out = pathlib.Path(__file__).resolve().parent.parent / 'assets' / 'img'
im = ImageOps.exif_transpose(Image.open(src)).convert('RGB')
for w in sorted({min(700, im.width), min(1400, im.width)}):
    f = out / f'{name}-{w}.webp'
    im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f, quality=80, method=6)
    print(f, f.stat().st_size // 1024, 'KB')
