#!/usr/bin/env python3
# SKY-BRANDING02 — montajes comparativos (PIL, CT261): strip por gap + GIFs por gap/modelo.
from PIL import Image, ImageDraw
import os

GAPS = [("f01", "f02", "g01_02"), ("f05", "f06", "g05_06"), ("f09", "f10", "g09_10")]
FR = "/root/sky-branding02-vfi/frames"
OUT = "/opt/ComfyUI/output"
DEST = "/root/sky-branding02-vfi/comparativa"
os.makedirs(DEST, exist_ok=True)
SEP, LBL = 6, 24


def flat_rgb(im):
    bg = Image.new("RGB", im.size, (0, 0, 0))
    if im.mode == "RGBA":
        bg.paste(im, mask=im.split()[3])
    else:
        bg.paste(im)
    return bg


for a, b, g in GAPS:
    o1 = flat_rgb(Image.open(f"{FR}/{a}.png"))
    o2 = flat_rgb(Image.open(f"{FR}/{b}.png"))
    r = flat_rgb(Image.open(f"{OUT}/VFI_RIFE_{g}_00002_.png"))
    f = flat_rgb(Image.open(f"{OUT}/VFI_FILM_{g}_00002_.png"))
    W, H = o1.size
    panels = [(o1, f"{a} original"), (r, "RIFE intermedio"), (f, "FILM intermedio"), (o2, f"{b} original")]
    strip = Image.new("RGB", (W * 4 + SEP * 3, H + LBL), (18, 18, 18))
    d = ImageDraw.Draw(strip)
    x = 0
    for im, t in panels:
        strip.paste(im, (x, LBL))
        d.text((x + 4, 5), t, fill=(255, 255, 255))
        x += W + SEP
    strip.save(f"{DEST}/comparativa_{g}.png")
    for name, mid in (("RIFE", r), ("FILM", f)):
        gifs = [fr.convert("P", palette=Image.ADAPTIVE) for fr in (o1, mid, o2)]
        gifs[0].save(f"{DEST}/gap_{g}_{name}.gif", save_all=True,
                     append_images=gifs[1:], duration=[150, 150, 600], loop=0)
    print(f"{g}: strip + 2 GIF OK")
print("MONTAGE_OK")