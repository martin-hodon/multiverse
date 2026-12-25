# sheet.py OUT IMG... : a contact sheet of renders, each cropped to its content box (the viewer's UI strip cut off) -- 2 columns
import sys
from PIL import Image
out, ims = sys.argv[1], sys.argv[2:]
tiles = []
for f in ims:
    im = Image.open(f).convert("RGB").crop((0, 40, 1100, 790))
    bg = im.getpixel((5, 5)); import PIL.ImageChops as C
    diff = C.difference(im, Image.new("RGB", im.size, bg)).convert("L").point(lambda v: 255 if v > 22 else 0)
    b = diff.getbbox() or (0, 0, im.size[0], im.size[1])
    pad = 20; b = (max(0, b[0] - pad), max(0, b[1] - pad), min(im.size[0], b[2] + pad), min(im.size[1], b[3] + pad))
    t = im.crop(b); t.thumbnail((640, 480)); tiles.append(t)
cols = 2; W = 640; rows = (len(tiles) + 1) // cols
sheet = Image.new("RGB", (W * cols, 480 * rows), (40, 44, 52))
for i, t in enumerate(tiles): sheet.paste(t, ((i % cols) * W, (i // cols) * 480))
sheet.save(out); print(out)
