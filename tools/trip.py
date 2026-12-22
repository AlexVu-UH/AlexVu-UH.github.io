"""Crop the SHPE convention photos for the home page.  Usage: python3 tools/trip.py FOLDER   (FOLDER holds fair.png, suits.png, circle.png, rockets.png, bold.png, unicorn.png, ti.png)
Each photo gets a small crop for the grid (shpe-NAME-*.webp) and a larger one that opens on click (shpe-NAME-full.webp). The crops leave out strangers' name badges."""
import sys
from PIL import Image
from photo import OUT
# fractions of the photo: left, top, right, bottom. First the crop for the grid, then the larger one.
CROPS = {'fair': ((.407, .277, 1, .668), (.371, .199, 1, .723)), 'suits': ((.054, 0, .723, .892), (0, 0, .872, .892)), 'circle': ((.051, .034, .913, .68), (0, .009, .904, .76)),
         'rockets': ((.0755, .2335, .3735, .457), (.13, .2215, .371, .493)), 'bold': ((.33, .3, .69, .57), (.3255, .253, 1, .579)), 'unicorn': ((.205, .632, .525, .872), None), 'ti': ((0, 0, 1, 1), (0, .075, 1, .85))}
def level(im):
    """The Texas Instruments invite was photographed at an angle: make its card square to the page."""
    import cv2, numpy as np
    s = np.array(im); k = s.shape[1] / 1659; a = np.float32([[2, 745], [1612, 440], [1668, 1705], [97, 1745]]) * k; b = np.float32([[10, 170], [1430, 170], [1430, 1170], [10, 1170]])
    return Image.fromarray(cv2.warpPerspective(s, cv2.getPerspectiveTransform(a, b), (1440, 1440), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE))


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    for n, (small, large) in CROPS.items():
        im = Image.open(f'{sys.argv[1]}/{n}.png').convert('RGB'); im = level(im) if n == 'ti' else im; cut = lambda b: im.crop([round(v * s) for v, s in zip(b, im.size * 2)]); a = cut(small); wide = a.width > a.height * 1.5
        for w in sorted({min(w, a.width) for w in ((720, 1200) if wide else (360, 720))}): a.resize((w, round(a.height * w / a.width)), Image.LANCZOS).save(f'{OUT}shpe-{n}-{w}.webp', quality=80, method=6)
        b = cut(large) if large else a; w = min(1400, b.width); b.resize((w, round(b.height * w / b.width)), Image.LANCZOS).save(f'{OUT}shpe-{n}-full.webp', quality=80, method=6); print(n, a.size, b.size)
