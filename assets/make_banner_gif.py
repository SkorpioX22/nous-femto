"""Build assets/banner.gif v2: exact bbox crop, typewriter reveal, CLI cursor blink.

Cursor = rightmost non-black run inside the HEADLINE row band only (the brown
block after FEMTO). Blink blacking restricted to that band so the subline
survives. Motion: terminal print-in, then cursor blink, loop.
"""
from PIL import Image

SRC = r"C:\Users\dcuyl\AppData\Local\Temp\opencode\images\ses_dee273861ffe8DaYFNgxxWXDhg\image_2182b9bb8002VV3DBLwTZtikwX.png"
OUT = r"C:\Users\dcuyl\Documents\opencode projects\nous-femto\assets\banner.gif"

img = Image.open(SRC).convert("RGB")
w, h = img.size
px = img.load()

def nonblack(p):
    return p[0] + p[1] + p[2] > 40

# 1. bbox of all content (headline + subline), padded
minx, miny, maxx, maxy = w, h, 0, 0
for y in range(h):
    for x in range(w):
        if nonblack(px[x, y]):
            minx = min(minx, x); maxx = max(maxx, x)
            miny = min(miny, y); maxy = max(maxy, y)
pad = 16
minx = max(0, minx - pad); miny = max(0, miny - pad)
maxx = min(w - 1, maxx + pad); maxy = min(h - 1, maxy + pad)
strip = img.crop((minx, miny, maxx + 1, maxy + 1))
sw, sh = strip.size

# 2. headline row band = rows above the first blank gap (subline lives below it)
rowfill = []
for y in range(sh):
    n = sum(1 for x in range(sw) if nonblack(strip.getpixel((x, y))))
    rowfill.append(n)
band_bottom = sh
run_start = None
for y, n in enumerate(rowfill):
    if n > 0:
        run_start = y if run_start is None else run_start
    elif run_start is not None and y - run_start > 8:
        band_bottom = y  # gap after headline block
        break
band_top = next(y for y, n in enumerate(rowfill) if n > 0)

# 3. cursor = rightmost non-black column-run within headline band
cols = []
for x in range(sw):
    n = sum(1 for y in range(band_top, band_bottom) if nonblack(strip.getpixel((x, y))))
    cols.append(n)
runs = []
start = None
gap = 0
for x, n in enumerate(cols):
    if n > 0:
        start = x if start is None else start
        gap = 0
    elif start is not None:
        gap += 1
        if gap >= 10:
            runs.append((start, x - gap))
            start = None
if start is not None:
    runs.append((start, sw - 1))
last = runs[-1]
# cursor = BROWN tail block (max r ~140) glued to the last run; letters are
# bright orange (max r ~255). Walk left from the run end while brown.
def col_max_r(x):
    return max(strip.getpixel((x, y))[0] for y in range(band_top, band_bottom))
x = last[1]
while x > last[0]:
    r = col_max_r(x)
    if 60 < r < 215:
        x -= 1
    else:
        break
cur_x0, cur_x1 = x + 1, last[1]
if not (8 <= cur_x1 - cur_x0 <= 90):
    # fallback: gap-based tail split (measured gap O->cursor = 9px)
    g = last[1]
    while g > last[0] and any(nonblack(strip.getpixel((g, y)))
                              for y in range(band_top, band_bottom)):
        g -= 1
    cur_x0, cur_x1 = g + 1, last[1]
print(f"headline band y {band_top}-{band_bottom}, runs={len(runs)}, "
      f"last_run {last}, cursor {cur_x0}-{cur_x1}")

# 4. frames
def frame(reveal_to, cursor_on):
    f = strip.copy()
    if reveal_to < sw:
        f.paste((0, 0, 0), (reveal_to, 0, sw, sh))
    if not cursor_on:
        # cursor is the rightmost element: black the full-height right zone so
        # no anti-aliased outline remnant survives (subline ends left of it)
        f.paste((0, 0, 0), (cur_x0, 0, sw, sh))
    return f

frames, durations = [], []
N = 14
for i in range(1, N + 1):
    x = int(sw * i / N)
    frames.append(frame(x, True))
    durations.append(70)
frames.append(frame(sw, True)); durations.append(900)   # hold, cursor on
for on in (False, True, False, True):
    frames.append(frame(sw, on)); durations.append(380)

# drop adjacent duplicates (PIL would merge silently anyway)
clean_f, clean_d = [frames[0]], [durations[0]]
for f, d in zip(frames[1:], durations[1:]):
    if list(f.getdata()) != list(clean_f[-1].getdata()):
        clean_f.append(f); clean_d.append(d)
    else:
        clean_d[-1] += d

clean_f[0].save(OUT, save_all=True, append_images=clean_f[1:],
                duration=clean_d, loop=0, optimize=False)
print("saved", OUT, f"{sw}x{sh}", len(clean_f), "frames")