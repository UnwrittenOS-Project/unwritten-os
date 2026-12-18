#!/usr/bin/env python3
# Unwritten OS mark: the W of "written", cut across and shifted like the U of
# UnknownOS's mark (~/unknownos/logo-ideas/unknownos_logo_b.svg), in a few
# colourings. Writes logo-ideas/w_*.svg, w_sheet.html and w_sheet.png.
#   python3 brand/mark.py
import os
import random
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "logo-ideas")

# A thick W in a 500x500 box, the U's stroke weight (75) and height.
W_PATH = ("M78 105 H153 L196 290 L222 190 H278 L304 290 L347 105 H422 "
          "L352 395 H272 L250 300 L228 395 H148 Z")
# The cut: a line from (0,300) up to (500,200), as in the U.
TOP = "0,0 500,0 500,200 0,300"
BOTTOM = "0,300 500,200 500,500 0,500"


def layer(clip_id, points, dx, dy, fill):
    return (f'<clipPath id="{clip_id}"><polygon points="{points}"/></clipPath>'
            f'<g transform="translate({dx},{dy})"><path d="{W_PATH}" fill="{fill}" '
            f'clip-path="url(#{clip_id})"/></g>')


def sliced(bg, top_shadow, face, bottom_shadow, face_bottom=None, extra_defs=""):
    face_bottom = face_bottom or face
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1000" '
            f'viewBox="0 0 500 500">{extra_defs}<rect width="500" height="500" fill="{bg}"/>'
            + layer("t1", TOP, 8, -14, top_shadow)
            + layer("t2", TOP, 18, -14, face)
            + layer("b1", BOTTOM, -26, 10, bottom_shadow)
            + layer("b2", BOTTOM, -16, 10, face_bottom)
            + '</svg>\n')


def written_lines(pid, ink, seed, pitch=16, thickness=8):
    # Lines of "text" in place of UnknownOS's rain: short rows of words, as if
    # the W were cut out of a written page. Small sizes want fewer, thicker lines.
    rng = random.Random(seed)
    rows = []
    for y in range(100, 410, pitch):
        x = 70
        while x < 430:
            word = rng.randint(14, 58) * pitch // 16
            rows.append(f'<rect x="{x}" y="{y}" width="{min(word, 430 - x)}" '
                        f'height="{thickness}" rx="{thickness / 4:.1f}" '
                        f'fill="{ink}" opacity="{rng.uniform(0.55, 1):.2f}"/>')
            x += word + rng.randint(8, 14) * pitch // 16
    return f'<pattern id="{pid}" patternUnits="userSpaceOnUse" width="500" height="500">{"".join(rows)}</pattern>'


IDEAS = {
    # name: (caption, svg)
    "w_copy": ("1 · Like UnknownOS's U: cyan and red shadows",
               sliced("#000", "#00e6e6", "#ffffff", "#ff0a45")),
    "w_ink_dark": ("2 · Our colours: pen-blue shadows, on black",
                   sliced("#0b0b0d", "#7aa2ff", "#ececec", "#2f5bd3")),
    "w_ink_light": ("3 · Our colours on paper",
                    sliced("#f3efe6", "#7aa2ff", "#161616", "#2f5bd3")),
    "w_written": ("4 · Filled with lines of writing, as UnknownOS's is with rain",
                  sliced("#0b0b0d", "#7aa2ff", "url(#lines)", "#2f5bd3",
                         extra_defs="<defs>" + written_lines("lines", "#ececec", 5) + "</defs>")),
}


FINAL = os.path.join(HERE, "final")


def written_mark(bg="#0b0b0d", pitch=16, thickness=8):
    # The chosen mark (idea 4).
    return sliced(bg, "#7aa2ff", "url(#lines)", "#2f5bd3",
                  extra_defs="<defs>" + written_lines("lines", "#ececec", 5, pitch, thickness)
                  + "</defs>")


def render(svg_path, png_path, size):
    # Chrome draws the pattern and clip paths exactly; ImageMagick's SVG reader does not.
    # It renders at 1000 pixels and ImageMagick scales down, which keeps small sizes clean.
    big = png_path + ".1000.png"
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", "--window-size=1000,1000",
                    f"--screenshot={big}", f"file://{svg_path}"], check=True, capture_output=True)
    subprocess.run(["magick", big, "-filter", "Lanczos", "-resize", f"{size}x{size}",
                    "-strip", png_path], check=True)
    os.remove(big)


def finals():
    # logo.svg: the mark on black, square; mark.svg: the same without the
    # background, for light pages too; favicon.svg: thicker lines for small sizes.
    os.makedirs(FINAL, exist_ok=True)
    files = {
        "logo.svg": written_mark(),
        "mark.svg": written_mark(bg="none"),
        "favicon.svg": written_mark(pitch=40, thickness=24),
    }
    for name, svg in files.items():
        with open(os.path.join(FINAL, name), "w") as f:
            f.write(svg.replace('<rect width="500" height="500" fill="none"/>', ""))
    # banner.svg: the mark and the name, for the GitHub profile, like UnknownOS's logo.png.
    inner = written_mark(bg="none").split(">", 1)[1].rsplit("</svg>", 1)[0]
    inner = inner.replace('<rect width="500" height="500" fill="none"/>', "")
    banner = ('<svg xmlns="http://www.w3.org/2000/svg" width="1018" height="220" viewBox="0 0 1018 220">'
              '<rect width="1018" height="220" rx="24" fill="#0b0b0d"/>'
              f'<svg x="40" y="10" width="200" height="200" viewBox="0 0 500 500">{inner}</svg>'
              '<text x="246" y="138" font-family="DejaVu Sans Mono" font-weight="bold" font-size="90" '
              'fill="#ececec">Unwritten OS</text>'
              '<rect x="903" y="72" width="42" height="75" fill="#7aa2ff"/></svg>\n')
    with open(os.path.join(FINAL, "banner.svg"), "w") as f:
        f.write(banner)
    big = os.path.join(FINAL, "banner.png")
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--default-background-color=00000000", "--window-size=1018,220",
                    f"--screenshot={big}", f"file://{FINAL}/banner.svg"], check=True, capture_output=True)
    for name, source, size in [("avatar.png", "logo.svg", 1000), ("logo-512.png", "logo.svg", 512),
                               ("apple-touch-icon.png", "logo.svg", 180),
                               ("favicon-32.png", "favicon.svg", 32)]:
        render(os.path.join(FINAL, source), os.path.join(FINAL, name), size)
    print(FINAL)


def main():
    finals()
    os.makedirs(OUT, exist_ok=True)
    cells = []
    for name, (caption, svg) in IDEAS.items():
        with open(os.path.join(OUT, f"{name}.svg"), "w") as f:
            f.write(svg)
        small = "".join(f'<img src="{name}.svg" width="{s}" height="{s}">' for s in (96, 48, 32))
        cells.append(f'<figure><img src="{name}.svg" width="360" height="360">'
                     f'<div class="small">{small}</div><figcaption>{caption}</figcaption></figure>')
    sheet = ('<!doctype html><meta charset="utf-8"><title>Unwritten OS mark ideas</title>'
             '<style>body{margin:0;background:#7d7d80;padding:24px;font:600 20px sans-serif;'
             'color:#fff;display:grid;grid-template-columns:repeat(2,380px);gap:28px}'
             'figure{margin:0}img{display:block}figure>img{border-radius:24px}'
             '.small{display:flex;gap:16px;align-items:end;margin:12px 0}'
             '.small img{border-radius:22%}</style>' + "".join(cells))
    with open(os.path.join(OUT, "w_sheet.html"), "w") as f:
        f.write(sheet)
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--window-size=860,1150", f"--screenshot={OUT}/w_sheet.png",
                    f"file://{OUT}/w_sheet.html"], check=True, capture_output=True)
    print(f"{OUT}/w_sheet.html")


if __name__ == "__main__":
    main()
