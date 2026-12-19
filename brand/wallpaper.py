#!/usr/bin/env python3
# Unwritten OS wallpaper ideas, in the mark's look: black ink, paper-white
# writing and the fountain pen's blue. Writes wallpaper-ideas/*.svg and .png
# (1920x1080) and sheet.html / sheet.png to compare them.
#   python3 brand/wallpaper.py         # the ideas
#   python3 brand/wallpaper.py final   # final/wallpaper.jpg, the chosen one (3)
import os
import random
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "wallpaper-ideas")
MARK = os.path.join(HERE, "final", "mark.svg")
W, H = 1920, 1080

BG = "#0b0b0d"
INK = "#ececec"
PEN = "#7aa2ff"
PEN_DEEP = "#2f5bd3"


def svg(body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
            f'viewBox="0 0 {W} {H}"><defs>{defs}</defs>{body}</svg>\n')


def writing(seed, x0, x1, y0, y1, pitch, thickness, ink, lo, hi):
    # Rows of "words": short rounded bars, as in the mark.
    rng = random.Random(seed)
    rows = []
    for y in range(y0, y1, pitch):
        x = x0 + rng.randint(0, 3) * pitch
        end = x1 - rng.randint(0, 8) * pitch
        while x < end:
            word = rng.randint(1, 4) * pitch + rng.randint(0, pitch)
            rows.append(f'<rect x="{x}" y="{y}" width="{min(word, end - x)}" height="{thickness}" '
                        f'rx="{thickness / 2:.1f}" fill="{ink}" opacity="{rng.uniform(lo, hi):.3f}"/>')
            x += word + rng.randint(pitch // 2, pitch)
    return "".join(rows)


def mark(x, y, size):
    # The logo itself (final/mark.svg), exactly as everywhere else.
    return f'<image href="file://{MARK}" x="{x}" y="{y}" width="{size}" height="{size}"/>'


def ruled_page():
    # A dark notebook page: faint ruled lines, the margin in pen blue, and the
    # cursor waiting on the first line. Calm behind windows and glass.
    lines = "".join(f'<rect x="0" y="{y}" width="{W}" height="1.5" fill="{INK}" opacity=".07"/>'
                    for y in range(150, H, 54))
    return svg(f'<rect width="{W}" height="{H}" fill="{BG}"/>{lines}'
               f'<rect x="300" y="0" width="2" height="{H}" fill="{PEN}" opacity=".45"/>'
               f'<rect x="330" y="160" width="20" height="40" fill="{PEN}"/>')


def written_page():
    # The whole screen a page of faint writing, with the mark at the lower right.
    return svg(f'<rect width="{W}" height="{H}" fill="{BG}"/>'
               f'{writing(5, 120, W - 120, 90, H - 60, 34, 8, INK, .035, .09)}'
               f'{mark(1300, 520, 480)}')


INK_DEFS = (
    f'<radialGradient id="g1" cx="28%" cy="70%" r="55%"><stop offset="0" stop-color="{PEN_DEEP}" stop-opacity=".85"/>'
    f'<stop offset="1" stop-color="{PEN_DEEP}" stop-opacity="0"/></radialGradient>'
    f'<radialGradient id="g2" cx="72%" cy="30%" r="45%"><stop offset="0" stop-color="{PEN}" stop-opacity=".55"/>'
    f'<stop offset="1" stop-color="{PEN}" stop-opacity="0"/></radialGradient>'
    '<filter id="swirl" x="-20%" y="-20%" width="140%" height="140%">'
    '<feTurbulence type="fractalNoise" baseFrequency=".0016 .0028" numOctaves="3" seed="7"/>'
    '<feDisplacementMap in="SourceGraphic" scale="420" xChannelSelector="R" yChannelSelector="G"/>'
    '<feGaussianBlur stdDeviation="18"/></filter>'
    '<filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="3"/>'
    '<feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .05 0"/></filter>')


def ink_body(bg):
    return (f'<rect width="{W}" height="{H}" fill="{bg}"/>'
            f'<g filter="url(#swirl)"><rect width="{W}" height="{H}" fill="url(#g1)"/>'
            f'<rect width="{W}" height="{H}" fill="url(#g2)"/></g>'
            f'<rect width="{W}" height="{H}" filter="url(#grain)"/>')


def ink_in_water():
    # A drop of pen ink spreading in dark water: soft blue clouds, which give
    # the glass of the dock and menus something to bend.
    return svg(ink_body("#07070a"), INK_DEFS)


def ink_and_mark():
    # The ink, quieter, with the mark in the middle of it.
    return svg(ink_body(BG) + f'<rect width="{W}" height="{H}" fill="{BG}" opacity=".4"/>'
               + mark(W // 2 - 210, H // 2 - 230, 420), INK_DEFS)


IDEAS = {
    "1-ruled-page": ("1 · Ruled page: faint lines, a blue margin, the cursor waiting", ruled_page),
    "2-written-page": ("2 · Written page: faint writing, the W at the lower right", written_page),
    "3-ink-in-water": ("3 · Ink in water: blue ink spreading in the dark", ink_in_water),
    "4-ink-and-mark": ("4 · Ink and mark: the ink, quieter, with the W in the middle", ink_and_mark),
}


def shoot(src, png, width, height):
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--allow-file-access-from-files",
                    f"--window-size={width},{height}", f"--screenshot={png}", f"file://{src}"],
                   check=True, capture_output=True)


def final():
    # The chosen wallpaper (idea 3), at 3840x2160 so it is sharp on any screen;
    # the desktop scales and crops it to fill, 16:10 screens included.
    big_w, big_h = 3840, 2160
    src = os.path.join(OUT, "final.svg")
    with open(src, "w") as f:
        f.write(ink_in_water().replace(f'width="{W}" height="{H}" viewBox',
                                       f'width="{big_w}" height="{big_h}" viewBox', 1))
    png = os.path.join(OUT, "final.png")
    shoot(src, png, big_w, big_h)
    jpg = os.path.join(HERE, "final", "wallpaper.jpg")
    subprocess.run(["magick", png, "-strip", "-quality", "94", "-sampling-factor", "4:4:4", jpg],
                   check=True)
    os.remove(png)
    os.remove(src)
    print(jpg)


def main():
    os.makedirs(OUT, exist_ok=True)
    cells = []
    for name, (caption, make) in IDEAS.items():
        path = os.path.join(OUT, f"{name}.svg")
        with open(path, "w") as f:
            f.write(make())
        shoot(path, os.path.join(OUT, f"{name}.png"), W, H)
        # A dock and a menu bar of frosted glass, to see the wallpaper behind them.
        cells.append(f'<figure><div class="shot"><img src="{name}.png">'
                     '<div class="bar"></div><div class="dock"></div></div>'
                     f'<figcaption>{caption}</figcaption></figure>')
    sheet = ('<!doctype html><meta charset="utf-8"><title>Unwritten OS wallpaper ideas</title>'
             '<style>body{margin:0;background:#2a2a2e;padding:24px;font:600 18px sans-serif;color:#eee;'
             'display:grid;grid-template-columns:repeat(2,800px);gap:24px}figure{margin:0}'
             '.shot{position:relative;width:800px;height:450px;border-radius:12px;overflow:hidden}'
             '.shot img{width:100%;height:100%;display:block}'
             '.bar,.dock{position:absolute;background:rgba(255,255,255,.12);backdrop-filter:blur(14px);'
             'border:1px solid rgba(255,255,255,.18)}'
             '.bar{top:0;left:0;right:0;height:14px;border-width:0 0 1px}'
             '.dock{bottom:10px;left:50%;width:300px;height:40px;margin-left:-150px;border-radius:14px}'
             'figcaption{margin-top:10px}</style>' + "".join(cells))
    with open(os.path.join(OUT, "sheet.html"), "w") as f:
        f.write(sheet)
    shoot(os.path.join(OUT, "sheet.html"), os.path.join(OUT, "sheet.png"), 1672, 1060)
    print(os.path.join(OUT, "sheet.png"))


if __name__ == "__main__":
    import sys
    final() if sys.argv[1:] == ["final"] else main()
