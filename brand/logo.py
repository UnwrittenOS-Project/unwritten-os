#!/usr/bin/env python3
# Unwritten OS logo ideas: wordmarks and a square mark, each in the dark and the
# light look, as SVG in logo-ideas/, plus sheet.html to compare them and
# sheet.png, a screenshot of it made with headless Chrome.
#   python3 brand/logo.py
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "logo-ideas")
FONT = "DejaVu Sans Mono"          # the font of the UnknownOS wordmark, our sibling
ADVANCE = 0.602                     # DejaVu Sans Mono advance width, in em
NAME = "Unwritten OS"

# Ink on paper, and paper-white on black; the cursor is fountain-pen blue.
LOOKS = {
    "dark": {"bg": "#0b0b0d", "ink": "#ececec", "ghost": "#5a5a60", "cursor": "#7aa2ff"},
    "light": {"bg": "#f3efe6", "ink": "#161616", "ghost": "#b9b3a6", "cursor": "#2f5bd3"},
}


def wordmark(look, kind, size=120, pad=80):
    c = LOOKS[look]
    adv = ADVANCE * size
    width = int(pad * 2 + (len(NAME) + 1) * adv)
    height = int(size * 2.4)
    base = int(height / 2 + size * 0.36)
    cap = size * 0.73
    cursor_x = pad + len(NAME) * adv + adv * 0.12
    text_attrs = (f'x="{pad}" y="{base}" font-family="{FONT}" font-weight="bold" '
                  f'font-size="{size}" xml:space="preserve"')
    defs = ""
    if kind == "cursor":
        # The name, and the cursor that waits for what comes next.
        body = f'<text {text_attrs} fill="{c["ink"]}">{NAME}</text>'
        body += (f'<rect x="{cursor_x:.1f}" y="{base - cap:.1f}" width="{adv * 0.76:.1f}" '
                 f'height="{cap + size * 0.1:.1f}" fill="{c["cursor"]}"/>')
    elif kind == "ghost":
        # "written" is only an outline: not written yet.
        body = (f'<text {text_attrs} fill="{c["ink"]}">Un'
                f'<tspan fill="none" stroke="{c["ink"]}" stroke-width="{size / 40:.1f}">written</tspan>'
                f' OS</text>')
        body += (f'<rect x="{cursor_x:.1f}" y="{base + size * 0.06:.1f}" width="{adv * 0.8:.1f}" '
                 f'height="{size * 0.09:.1f}" fill="{c["cursor"]}"/>')
    elif kind == "ruled":
        # Letters filled with the lines of a ruled page, like the rain fills UnknownOS.
        step = size / 12
        defs = (f'<defs><pattern id="ruled" patternUnits="userSpaceOnUse" width="10" '
                f'height="{step:.2f}"><rect width="10" height="{step * 0.55:.2f}" '
                f'fill="{c["ink"]}"/></pattern></defs>')
        body = (f'<text {text_attrs} fill="url(#ruled)" stroke="{c["ink"]}" '
                f'stroke-width="{size / 60:.1f}">{NAME}</text>')
        body += (f'<line x1="{pad - adv * 0.4:.1f}" y1="{base - cap - size * 0.25:.1f}" '
                 f'x2="{pad - adv * 0.4:.1f}" y2="{base + size * 0.3:.1f}" '
                 f'stroke="{c["cursor"]}" stroke-width="{size / 30:.1f}"/>')
    else:
        raise ValueError(kind)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">{defs}<rect width="100%" height="100%" '
            f'fill="{c["bg"]}"/>{body}</svg>\n')


def mark(look, size=512):
    # U and an underscore cursor on a rounded square: the avatar and the favicon.
    c = LOOKS[look]
    fs = size * 0.62
    adv = ADVANCE * fs
    x = (size - 2 * adv) / 2
    base = size * 0.68
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
            f'viewBox="0 0 {size} {size}"><rect width="{size}" height="{size}" '
            f'rx="{size * 0.22:.0f}" fill="{c["ink"]}"/>'
            f'<text x="{x:.1f}" y="{base:.1f}" font-family="{FONT}" font-weight="bold" '
            f'font-size="{fs:.0f}" fill="{c["bg"]}">U</text>'
            f'<rect x="{x + adv * 1.08:.1f}" y="{base + fs * 0.02:.1f}" width="{adv * 0.8:.1f}" '
            f'height="{fs * 0.1:.1f}" fill="{c["cursor"]}"/></svg>\n')


IDEAS = [
    ("cursor", "1 · The name and a cursor waiting for what comes next"),
    ("ghost", "2 · \u201cwritten\u201d only as an outline: not written yet"),
    ("ruled", "3 · Letters filled with ruled-paper lines, and a margin line"),
]


def main():
    os.makedirs(OUT, exist_ok=True)
    rows = []
    for kind, caption in IDEAS:
        cells = []
        for look in LOOKS:
            name = f"{kind}_{look}.svg"
            with open(os.path.join(OUT, name), "w") as f:
                f.write(wordmark(look, kind))
            cells.append(f'<img src="{name}">')
        rows.append(f'<h2>{caption}</h2><div class="pair">{"".join(cells)}</div>')
    marks = []
    for look in LOOKS:
        name = f"mark_{look}.svg"
        with open(os.path.join(OUT, name), "w") as f:
            f.write(mark(look))
        marks += [f'<img src="{name}" width="{s}" height="{s}">' for s in (256, 64, 32)]
    rows.append('<h2>4 · Mark: U and a cursor, for the avatar and the favicon</h2>'
                f'<div class="marks">{"".join(marks)}</div>')
    sheet = ('<!doctype html><meta charset="utf-8"><title>Unwritten OS logo ideas</title>'
             '<style>body{margin:0;background:#7d7d80;padding:24px;font:600 22px sans-serif;'
             'color:#fff}h2{margin:28px 0 12px}.pair{display:grid;grid-template-columns:1fr 1fr;'
             'gap:16px}.pair img{width:100%;display:block;border-radius:10px}.marks{display:flex;'
             'gap:28px;align-items:end}</style>' + "".join(rows))
    with open(os.path.join(OUT, "sheet.html"), "w") as f:
        f.write(sheet)
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--window-size=1600,1500", f"--screenshot={OUT}/sheet.png",
                    f"file://{OUT}/sheet.html"], check=True, capture_output=True)
    print(f"{OUT}/sheet.html")


if __name__ == "__main__":
    main()
