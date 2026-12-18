#!/usr/bin/env python3
# Unwritten OS boot animation, as preview videos: on a blank page a cursor
# blinks, types "Unwritten OS" letter by letter, waits blinking while the
# system loads, and the page fades out. One video for the dark look and one
# for the light look, in out/.
#   python3 brand/boot.py
# Made with ImageMagick and ffmpeg, like UnknownOS's Unknown Rain.
import os
import random
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
ADVANCE = 0.602                     # DejaVu Sans Mono advance width, in em
NAME = "Unwritten OS"
W, H, FPS = 1920, 1080, 30
PT = 110

# The same looks as logo.py.
LOOKS = {
    "dark": {"bg": (11, 11, 13), "ink": (236, 236, 236), "cursor": (122, 162, 255)},
    "light": {"bg": (243, 239, 230), "ink": (22, 22, 22), "cursor": (47, 91, 211)},
}

# Timeline, in seconds.
WAIT = 1.0           # the cursor blinks on the blank page
TYPE_START = WAIT
BLINK = 0.53         # half a blink period, like a terminal's
HOLD_END = 6.6       # typed, blinking while the system loads
FADE_END = 8.0       # the page fades to its background

# Typing is a little uneven, as a person types; the space takes a breath.
rng = random.Random(11)
times = []
t = TYPE_START
for ch in NAME:
    times.append(t)
    t += 0.22 if ch == " " else rng.uniform(0.10, 0.17)
TYPE_END = t


def mix(a, b, k):
    return tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def frame(job):
    look, i, folder = job
    c = LOOKS[look]
    s = i / FPS
    typed = sum(1 for when in times if when <= s)
    # The cursor stays lit while typing and blinks while waiting.
    typing = TYPE_START <= s < TYPE_END
    cursor_on = typing or int(s / BLINK) % 2 == 0
    fade = 0.0 if s < HOLD_END else min(1.0, (s - HOLD_END) / (FADE_END - HOLD_END))
    ink = mix(c["ink"], c["bg"], fade)
    cursor = mix(c["cursor"], c["bg"], fade)

    adv = ADVANCE * PT
    x0 = (W - (len(NAME) + 1) * adv) / 2
    base = H / 2 + PT * 0.36
    cap = PT * 0.73
    cmd = ["magick", "-size", f"{W}x{H}", f"xc:rgb{c['bg']}"]
    text = NAME[:typed]
    if text.strip():
        cmd += ["-font", FONT, "-pointsize", str(PT), "-fill", f"rgb{ink}",
                "-annotate", f"+{x0:.0f}+{base:.0f}", text]
    if cursor_on:
        cx = x0 + typed * adv + adv * 0.12
        cmd += ["-fill", f"rgb{cursor}", "-draw",
                f"rectangle {cx:.0f},{base - cap:.0f} {cx + adv * 0.76:.0f},{base + PT * 0.1:.0f}"]
    cmd += ["-depth", "8", f"PNG24:{folder}/{i:04d}.png"]
    subprocess.run(cmd, check=True)


def main():
    os.makedirs(OUT, exist_ok=True)
    count = round(FADE_END * FPS)
    for look in LOOKS:
        folder = os.path.join(OUT, f"frames_{look}")
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        with ThreadPoolExecutor(os.cpu_count() or 4) as pool:
            list(pool.map(frame, [(look, i, folder) for i in range(count)]))
        video = os.path.join(OUT, f"unwritten_{look}.mp4")
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS),
                        "-i", f"{folder}/%04d.png", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-crf", "18", "-movflags", "+faststart", video], check=True)
        print(video)


if __name__ == "__main__":
    main()
