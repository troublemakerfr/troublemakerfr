"""Living ASCII portrait: materialises top-to-bottom, then keeps moving
(shimmer ripples, a wavy light band sweeping across, flickering glyphs).
Usage: python make_living.py photo.jpg"""
import sys, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

SRC = sys.argv[1] if len(sys.argv) > 1 else "photo.jpg"
COLS, CHARS = 130, " .`'-:;~=+*xo#%@"
BG = (22, 15, 34)
STOPS = [(0.00, (58, 40, 92)), (0.30, (183, 156, 237)), (0.55, (240, 80, 122)),
         (0.78, (245, 184, 46)), (1.00, (255, 244, 230))]
CW, CH = 5, 9
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 8)
SCALE = 1.0                              # output GIF scale
INTRO, LOOP = 10, 24

def ramp(v):
    v = min(max(v, 0.0), 1.0)
    for (a, ca), (b, cb) in zip(STOPS, STOPS[1:]):
        if v <= b:
            t = (v - a) / (b - a); return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
    return STOPS[-1][1]

raw = Image.open(SRC).convert("RGB"); W0, H0 = raw.size
raw = raw.crop((int(W0*.04), int(H0*.03), int(W0*.96), int(H0*.80)))
g = cv2.createCLAHE(clipLimit=3.5, tileGridSize=(6, 6)).apply(np.asarray(raw.convert("L"))).astype(float) / 255
h, w = g.shape; yy, xx = np.mgrid[0:h, 0:w]
r = np.sqrt(((xx - w*.47)/(w*.50))**2 + ((yy - h*.40)/(h*.58))**2)
g = np.clip((g**0.7) * np.clip(1.15 - r, 0, 1)**1.1 * 1.3, 0, 1); g[g < .10] = 0
rows = int(COLS * h / w * (CW / CH))
base = np.asarray(Image.fromarray((g*255).astype(np.uint8)).resize((COLS, rows), Image.LANCZOS), dtype=float) / 255
Y, X = np.mgrid[0:rows, 0:COLS]
rng = np.random.default_rng(3)
print("grid", COLS, "x", rows)

# eye boxes (cols, rows) found from the photo layout; tweak if the photo changes
EYES = [(54.5, 25, 8, 3.2), (78.5, 30, 8, 3.2)]  # centre col, centre row, half-width, half-height (grid units)

def frame(t, reveal_rows, blink):
    ph = 2 * math.pi * t / LOOP
    v = base.copy()
    lit = base > 0.12
    # soft shimmer ripple travelling diagonally
    v += 0.05 * np.sin(ph + X * 0.18 + Y * 0.11) * lit
    # wavy light band sweeping across, snake-like
    pos = (t / LOOP) * (COLS + rows * 0.5 + 40) - 20
    band = np.exp(-(((X + Y * 0.5 + 6 * np.sin(Y * 0.22 + ph)) - pos) ** 2) / (2 * 7 ** 2))
    v += 0.30 * band * lit
    if blink:
        for cx, cy, a, b in EYES:
            m = (((X - cx) / a) ** 2 + ((Y - cy) / b) ** 2) < 1
            v[m] *= 0.25
    img = Image.new("RGB", (COLS * CW, rows * CH), BG); d = ImageDraw.Draw(img)
    jit = rng.random((rows, COLS))
    for y in range(min(reveal_rows, rows)):
        for x in range(COLS):
            val = v[y, x]
            if val < 0.05: continue
            i = int(min(max(val, 0), 1) * (len(CHARS) - 1))
            if lit[y, x] and jit[y, x] < 0.04: i = max(1, min(len(CHARS) - 1, i + (1 if jit[y, x] < 0.02 else -1)))
            if CHARS[i] != " ": d.text((x*CW, y*CH), CHARS[i], fill=ramp(val), font=FONT)
    return img.resize((int(img.width*SCALE), int(img.height*SCALE)), Image.LANCZOS)

frames, durs = [], []
for i in range(1, INTRO + 1):                      # materialise
    frames.append(frame(0, int(rows * i / INTRO), False)); durs.append(80)
for t in range(LOOP):                              # keep living
    frames.append(frame(t, rows, False)); durs.append(110)
frames[0].save("assets/ascii-portrait.gif", save_all=True, append_images=frames[1:], duration=durs, loop=0, optimize=True)
print(len(frames), "frames")
