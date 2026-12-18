#!/usr/bin/env python3
"""Unwritten OS contributors image: the W mark cut out of a page written full
of contributor names, only whole names, none cut by the edges or by the W.
After UnknownOS's ~/unknownos/matrix/contrib.py, in pen-blue ink.
  python3 brand/contrib.py      -> out/contributors.png and out/contributors.webp
"""
import os
import random
import subprocess
import tempfile

NAMES = ["frs49", "Claude"]          # add new contributors here
S = 2048
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out", "contributors.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
COLORS = [(38, 64, 150), (47, 91, 211), (90, 130, 240), (122, 162, 255), (185, 205, 255)]
BG = (11, 11, 13)

# The W of mark.py, in its 500x500 box, cut across from (0,300) to (500,200).
W_PATH = ("M78 105 H153 L196 290 L222 190 H278 L304 290 L347 105 H422 "
          "L352 395 H272 L250 300 L228 395 H148 Z")
TOP = [(0, 0), (500, 0), (500, 200), (0, 300)]
BOTTOM = [(0, 300), (500, 200), (500, 500), (0, 500)]
K = S / 500

rng = random.Random(49)
os.chdir(tempfile.mkdtemp())


def magick(*a):
    return subprocess.run(["magick", *map(str, a)], check=True, capture_output=True).stdout


def piece(name, region, dx, dy):
    # The W shifted by (dx, dy), kept only inside one side of the cut, as a white mask.
    pts = " ".join(f"{x * K:.1f},{y * K:.1f}" for x, y in region)
    magick("-size", f"{S}x{S}", "xc:black", "-fill", "white",
           "-draw", f"translate {dx * K:.1f},{dy * K:.1f} scale {K:.4f},{K:.4f} path '{W_PATH}'",
           "(", "-size", f"{S}x{S}", "xc:black", "-fill", "white", "-draw", f"polygon {pts}", ")",
           "-compose", "multiply", "-composite", name)


# The face of the W and its two blue shadows, as in mark.py.
piece("face_top.png", TOP, 18, -14)
piece("face_bottom.png", BOTTOM, -16, 10)
piece("shadow_top.png", TOP, 8, -14)
piece("shadow_bottom.png", BOTTOM, -26, 10)
magick("face_top.png", "face_bottom.png", "-compose", "lighten", "-composite", "face.png")


def gray(name, *ops):
    return magick(name, *ops, "-depth", 8, "gray:-")


face = gray("face.png")
# A thin pale-blue edge, so the black W reads against the dark page.
edge = gray("face.png", "-morphology", "EdgeOut", "Disk:4")
shadow_top = gray("shadow_top.png")
shadow_bottom = gray("shadow_bottom.png")
# Room around the W, so no name touches it.
keep = gray("face.png", "(", "shadow_top.png", "shadow_bottom.png", "-compose", "lighten",
            "-composite", ")", "-compose", "lighten", "-composite", "-morphology", "Dilate", "Disk:14")

occ = [bytearray(S) for _ in range(S)]
img = bytearray(bytes(BG) * (S * S))
for i in range(S * S):
    f, t, b, e = face[i], shadow_top[i], shadow_bottom[i], edge[i]
    if f or t or b or e:
        c = list(BG)
        for al, col in ((t, (122, 162, 255)), (b, (47, 91, 211)), (e, (200, 215, 255)),
                        (f, (0, 0, 0))):
            c = [(c[k] * (255 - al) + col[k] * al) // 255 for k in range(3)]
        img[i * 3:i * 3 + 3] = bytes(c)
    if keep[i] > 20:
        occ[i // S][i % S] = 1

cache = {}


def glyph(name, fs, vert):
    key = (name, fs, vert)
    if key not in cache:
        magick("-background", "black", "-fill", "white", "-font", FONT, "-pointsize", fs,
               f"label:{name}", "-trim", "+repage", *(["-rotate", "-90"] if vert else []),
               "-depth", 8, "g.pgm")
        data = open("g.pgm", "rb").read()
        _, dim, _, px = data.split(b"\n", 3)
        w, h = map(int, dim.split())
        cache[key] = (w, h, px)
    return cache[key]


def free(x, y, w, h, gap):
    if x < 3 or y < 3 or x + w > S - 3 or y + h > S - 3:
        return False
    return all(occ[j].find(1, x - gap, x + w + gap) < 0 for j in range(y - gap, y + h + gap))


count = 0


def place(x, y, name, fs, vert):
    global count
    w, h, px = glyph(name, fs, vert)
    if not free(x, y, w, h, 2):
        return False
    col = rng.choice(COLORS)
    for j in range(h):
        occ[y + j][x:x + w] = b"\x01" * w
        for i in range(w):
            a = px[j * w + i]
            if a:
                p = ((y + j) * S + x + i) * 3
                img[p:p + 3] = bytes((BG[k] * (255 - a) + col[k] * a) // 255 for k in range(3))
    count += 1
    return True


# Mostly lines of writing, so mostly across; a few big names first, then the gaps.
for fs, tries in ((34, 500), (28, 1000), (23, 2500), (19, 5000)):
    for _ in range(tries):
        place(rng.randrange(S), rng.randrange(S), rng.choice(NAMES), fs, rng.random() < .25)
for fs in (16, 14, 12, 11, 10):
    for y in range(3, S, 2):
        for x in range(3, S, 2):
            if not occ[y][x]:
                v = rng.random() < .25
                n = rng.choice(NAMES)
                place(x, y, n, fs, v) or place(x, y, n, fs, not v)
    print(fs, count, flush=True)

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open("out.ppm", "wb").write(b"P6\n%d %d\n255\n" % (S, S) + bytes(img))
magick("out.ppm", OUT)
magick(OUT, "-resize", "1600x1600", "-quality", "82", OUT.replace(".png", ".webp"))
print(OUT)
