# sheet.py OUT IMG... : the renders cropped to the animal (the viewer's background and panels cut away) and tiled
# two across -- to look at several views at once without losing resolution (rework/bigmam, 2026-11-21)
import sys
from PIL import Image
def crop(p):
    im = Image.open(p).convert("RGB").crop((0, 40, 1100, 795))
    bg = im.getpixel((5, 5)); W, H = im.size; px = im.load()
    xs, ys = [], []
    for y in range(0, H, 3):
        for x in range(0, W, 3):
            r, g, b = px[x, y]
            if abs(r - bg[0]) + abs(g - bg[1]) + abs(b - bg[2]) > 75: xs.append(x); ys.append(y)
    if not xs: return im
    m = 14
    return im.crop((max(0, min(xs) - m), max(0, min(ys) - m), min(W, max(xs) + m), min(H, max(ys) + m)))
out, files = sys.argv[1], sys.argv[2:]
ims = [crop(f) for f in files]
cols = 2 if len(ims) > 1 else 1
w = max(i.size[0] for i in ims); h = max(i.size[1] for i in ims)
rows = (len(ims) + cols - 1) // cols
S = Image.new("RGB", (w * cols, h * rows), (40, 44, 52))
for k, im in enumerate(ims): S.paste(im, ((k % cols) * w, (k // cols) * h))
if S.size[0] > 1800: S = S.resize((1800, int(S.size[1] * 1800 / S.size[0])))
S.save(out)
print(out, S.size)
