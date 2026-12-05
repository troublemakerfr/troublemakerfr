"""Turn a photo into a floral-colored ASCII portrait (PNG + reveal GIF).
Usage: python make_portrait.py photo.jpg
"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageEnhance

SRC = sys.argv[1] if len(sys.argv) > 1 else "photo.jpg"
COLS = 150                      # grid width in characters
CHARS = " .`'-:;~=+*xo#%@"      # dark -> light density ramp (rendered light-on-dark)
BG = (22, 15, 34)               # deep plum night
# luminance -> colour: plum, lavender, tulip, sunflower, lily cream
STOPS = [(0.00, (58, 40, 92)), (0.30, (183, 156, 237)), (0.55, (240, 80, 122)),
         (0.78, (245, 184, 46)), (1.00, (255, 244, 230))]
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 9)
CW, CH = 6, 11                  # cell size in px

def ramp(v):
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if v <= b:
            t = (v - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
    return STOPS[-1][1]

import cv2
raw = Image.open(SRC).convert("RGB")
W, H = raw.size
raw = raw.crop((int(W * 0.04), int(H * 0.03), int(W * 0.96), int(H * 0.80)))   # tighten on face + shoulders
gray = np.asarray(raw.convert("L"))
gray = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(6, 6)).apply(gray)          # local contrast so the face reads
g = gray.astype(float) / 255.0
h, w = g.shape
yy, xx = np.mgrid[0:h, 0:w]
# soft oval vignette: fades the busy background into the dark page
r = np.sqrt(((xx - w * 0.47) / (w * 0.50)) ** 2 + ((yy - h * 0.40) / (h * 0.58)) ** 2)
mask = np.clip(1.15 - r, 0, 1) ** 1.1
g = np.clip((g ** 0.7) * mask * 1.3, 0, 1)
g[g < 0.10] = 0
img = Image.fromarray((g * 255).astype(np.uint8))
rows = int(COLS * img.height / img.width * (CW / CH))
small = np.asarray(img.resize((COLS, rows), Image.LANCZOS), dtype=float) / 255.0

def render(upto_row=None):
    canvas = Image.new("RGB", (COLS * CW, rows * CH), BG)
    d = ImageDraw.Draw(canvas)
    for y in range(rows if upto_row is None else upto_row):
        for x in range(COLS):
            v = small[y, x]
            ch = CHARS[int(v * (len(CHARS) - 1))]
            if ch != " ":
                d.text((x * CW, y * CH), ch, fill=ramp(v), font=FONT)
    return canvas

full = render()
full.save("assets/ascii-portrait.png")

# top-to-bottom "materialise" animation
frames = [render(int(rows * i / 24)).resize((full.width // 2, full.height // 2), Image.LANCZOS) for i in range(1, 25)]
frames += [frames[-1]] * 16
frames[0].save("assets/ascii-portrait.gif", save_all=True, append_images=frames[1:],
               duration=[90] * 24 + [120] * 16, loop=0, optimize=True)
print("grid", COLS, "x", rows, "->", full.size)
