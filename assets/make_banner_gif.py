"""Crop banner to strip + add blinking CLI cursor -> assets/banner.gif"""
from PIL import Image

SRC = r"C:\Users\dcuyl\AppData\Local\Temp\opencode\images\ses_dee273861ffe8DaYFNgxxWXDhg\image_2182b9bb8002VV3DBLwTZtikwX.png"
OUT = r"C:\Users\dcuyl\Documents\opencode projects\nous-femto\assets\banner.gif"

img = Image.open(SRC).convert("RGB")
w, h = img.size
# text band: "NOUS FEMTO" ~y340, subline ~y460 (of 1024)
top, bottom = int(h * 0.30), int(h * 0.48)
strip = img.crop((0, top, w, bottom))

# locate cursor: bright brown block right of "FEMTO" (~x 660-700 region) - blink the last
# 6% width of the strip (cursor area) between orange-on and black.
frames = []
sw, sh = strip.size
cut = int(sw * 0.955)  # cursor tail zone
on = strip.copy()
off = strip.copy()
px = off.load()
for x in range(cut, sw):
    for y in range(sh):
        r, g, b = px[x, y]
        if r > 60:  # cursor pixels are bright/brown vs pure black bg
            px[x, y] = (0, 0, 0)
frames = [on, off]

frames[0].save(
    OUT,
    save_all=True,
    append_images=frames[1:],
    duration=530,
    loop=0,
    optimize=True,
)
print("saved", OUT, strip.size)