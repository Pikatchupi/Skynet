#!/usr/bin/env python3
# SKY-BRANDING02 — ensamblaje GIFs completos RIFE/FILM (CT261, venv PIL + gifsicle).
# Secuencia 23 frames: K1 M1 K2 M2 ... K11 M11 K12.
# Delays (cs): K1-K10=16, M1-M10=17, K11=233 (pausa intencionada intacta), M11=17, K12=16
#   -> total 596 cs = 5960 ms (identico al original). Resolucion 352x354 conservada.
# Transparencia: paleta global del GIF original (indice 34 reservado); keyframes con su alpha
# original; intermedios con alpha = min(alpha_i, alpha_{i+1}) (transparente solo si ambos lo son).
# gifsicle --disposal=2 -O3.
from PIL import Image, ImageChops
import os, subprocess

BASE = "/root/sky-branding02-vfi"
ORIG = f"{BASE}/skynet-splash.gif"
OUTDIR = f"{BASE}/ensamblaje"
os.makedirs(OUTDIR, exist_ok=True)

KEY = [Image.open(f"{BASE}/f{i:02d}.png").convert("RGBA") for i in range(1, 13)]
W, H = KEY[0].size

ogif = Image.open(ORIG)
TINDEX = ogif.info.get("transparency")
assert TINDEX is not None, "GIF original sin transparencia — revisar"
pal_src = ogif.convert("P")
PAL = pal_src.getpalette()


def nearest_not_t(idx):
    if idx != TINDEX:
        return idx
    r0, g0, b0 = PAL[idx * 3:idx * 3 + 3]
    best, bd = 0, 1 << 30
    for j in range(256):
        if j == TINDEX:
            continue
        r, g, b = PAL[j * 3:j * 3 + 3]
        d = (r - r0) ** 2 + (g - g0) ** 2 + (b - b0) ** 2
        if d < bd:
            bd, best = d, j
    return best


REMAP = [nearest_not_t(i) for i in range(256)]


def frame_p(rgb_im, alpha_L):
    q = rgb_im.convert("RGB").quantize(palette=pal_src, dither=0).point(REMAP)
    if alpha_L is not None:
        zero_mask = alpha_L.point(lambda v: 255 if v == 0 else 0)
        tcol = Image.new("P", q.size, TINDEX)
        q = Image.composite(tcol, q, zero_mask)
    return q


def mid_alpha(i):  # min(alpha_i, alpha_{i+1}) — 0-based index i between frame i and i+1
    return ImageChops.darker(KEY[i].getchannel("A"), KEY[i + 1].getchannel("A"))


def vfi_mid(model, gap):
    p = f"/opt/ComfyUI/output/VFI2_{model}_{gap}_00002_.png"
    assert os.path.exists(p), f"falta {p}"
    return Image.open(p).convert("RGB")


def build_and_encode(model):
    frames, delays = [], []
    for i in range(12):
        frames.append(frame_p(KEY[i], KEY[i].getchannel("A")))
        delays.append(233 if i == 10 else 16)  # K11 = pausa intencionada
        if i < 11:
            gap = f"g{i+1:02d}_{i+2:02d}"
            frames.append(frame_p(vfi_mid(model, gap), mid_alpha(i)))
            delays.append(17)
    assert len(frames) == 23 and sum(delays) == 596, (len(frames), sum(delays))
    tmp = f"{OUTDIR}/frames_{model}"
    os.makedirs(tmp, exist_ok=True)
    paths = []
    for n, (fr, d) in enumerate(zip(frames, delays), 1):
        p = f"{tmp}/f{n:02d}.gif"  # gifsicle solo acepta entrada GIF; PNG->GIF monoframe lossless
        fr.save(p, transparency=TINDEX)
        paths.append((p, d))
    out = f"{OUTDIR}/skynet-splash-{model}.gif"
    cmd = ["gifsicle"]
    for p, d in paths:
        cmd += ["--delay", str(d), p]
    cmd += ["--disposal=2", "-O3"]  # salida por stdout: la escritura a fichero de este
    with open(out, "wb") as fo:    # build falla ("No such file or directory") en CT261
        r = subprocess.run(cmd, stdout=fo, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError(f"gifsicle fallo ({r.returncode}): {r.stderr.decode()[:400]}")
    # verificacion
    chk = Image.open(out)
    n = 0
    total_ms = 0
    durs = []
    try:
        while True:
            chk.seek(n)
            durs.append(chk.info.get("duration"))
            total_ms += chk.info.get("duration") or 0
            n += 1
    except EOFError:
        pass
    delays_ms = [d * 10 for d in delays]  # delays en cs; PIL lee en ms
    c0 = Image.open(out)
    c0.seek(0)
    z_out = sum(1 for v in c0.convert("RGBA").getchannel("A").tobytes() if v == 0)
    z_orig = sum(1 for v in KEY[0].getchannel("A").tobytes() if v == 0)
    print(f"{model}: frames={n} total_ms={total_ms} size={chk.size} "
          f"delays_ok={durs == delays_ms} tRNS={c0.info.get('transparency') is not None} "
          f"transparent_px_f0={z_out} (original={z_orig}) bytes={os.path.getsize(out)}")
    assert n == 23 and total_ms == 5960 and chk.size == (W, H)
    assert durs == delays_ms and z_out == z_orig


for m in ("RIFE", "FILM"):
    build_and_encode(m)
print("ENSAMBLAJE_OK")