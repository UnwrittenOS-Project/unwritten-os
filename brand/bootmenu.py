#!/usr/bin/env python3
# Unwritten OS boot menus of the live image: the background, with the mark and
# the name above the menu, for GRUB (UEFI, 800x600) and syslinux (BIOS,
# 640x480), and GRUB's theme and syslinux's colours in our look. Writes them
# into config/bootloaders/, where live-build takes them in place of its own:
#   python3 brand/bootmenu.py
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
BOOTLOADERS = os.path.join(HERE, "..", "config", "bootloaders")
MARK = os.path.join(HERE, "final", "mark.svg")
SCRATCH = os.path.join(HERE, "out", "bootmenu")

BG = "#0b0b0d"
INK = "#ececec"
DIM = "#8a8a90"
PEN = "#7aa2ff"


def splash(width, height, top):
    # The mark and the name with its cursor, centred above the menu, which
    # starts at top + 46% of the height.
    mark = round(height * 0.2)
    pt = round(height * 0.06)
    name_w = pt * 0.602 * 13
    x = (width - name_w) / 2
    base = top + mark + pt * 1.25
    cursor_x = x + 12 * pt * 0.602 + pt * 0.07
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}"><rect width="{width}" height="{height}" fill="{BG}"/>'
            f'<image href="file://{MARK}" x="{(width - mark) / 2:.0f}" y="{top}" width="{mark}" height="{mark}"/>'
            f'<text x="{x:.1f}" y="{base:.1f}" font-family="DejaVu Sans Mono" font-weight="bold" '
            f'font-size="{pt}" fill="{INK}">Unwritten OS</text>'
            f'<rect x="{cursor_x:.1f}" y="{base - pt * 0.73:.1f}" width="{pt * 0.46:.1f}" '
            f'height="{pt * 0.83:.1f}" fill="{PEN}"/></svg>\n')


def render(svg, png, width, height):
    os.makedirs(SCRATCH, exist_ok=True)
    src = os.path.join(SCRATCH, os.path.basename(png) + f".{width}.svg")
    with open(src, "w") as f:
        f.write(svg)
    shot = src + ".png"
    subprocess.run(["google-chrome", "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    "--allow-file-access-from-files", f"--window-size={width},{height}",
                    f"--screenshot={shot}", f"file://{src}"], check=True, capture_output=True)
    # Boot loaders want a plain 8-bit RGB PNG.
    os.makedirs(os.path.dirname(png), exist_ok=True)
    subprocess.run(["magick", shot, "-alpha", "off", "-strip", "-depth", "8", f"PNG24:{png}"], check=True)


GRUB_THEME = f"""desktop-image: "../splash.png"
title-text: ""
message-font: "Unifont Regular 16"
message-color: "{INK}"
terminal-font: "Unifont Regular 16"

#help bar at the bottom
+ label {{
        top = 100%-50
        left = 0
        width = 100%
        height = 20
        text = "@KEYMAP_SHORT@"
        align = "center"
        color = "{DIM}"
        font = "Unifont Regular 16"
}}

#boot menu
+ boot_menu {{
        left = 20%
        width = 60%
        top = 52%
        height = 48%-80
        item_color = "{DIM}"
        item_font = "Unifont Regular 16"
        selected_item_color = "{PEN}"
        selected_item_font = "Unifont Regular 16"
        item_height = 16
        item_padding = 0
        item_spacing = 6
        icon_width = 0
        icon_height = 0
        item_icon_space = 0
}}

#progress bar
+ progress_bar {{
        id = "__timeout__"
        left = 20%
        top = 100%-80
        height = 16
        width = 60%
        font = "Unifont Regular 16"
        text_color = "{BG}"
        fg_color = "{PEN}"
        bg_color = "#2a2a30"
        border_color = "#2a2a30"
        text = "@TIMEOUT_NOTIFICATION_LONG@"
}}
"""

# live-build's stdmenu.cfg in our colours: the menu title is drawn on the
# background, so the menu's own is hidden.
STDMENU = f"""menu background splash.png
menu color title	* #00000000 *
menu color border	* #00000000 #00000000 none
menu color unsel	* #ff8a8a90 #00000000 none
menu color hotkey	* #ffececec #00000000 none
menu color sel		* #ff0b0b0d #ff7aa2ff none
menu color hotsel	* #ff0b0b0d #ff7aa2ff none
menu color tabmsg	* #ff8a8a90 #00000000 none
menu color timeout_msg	* #ff8a8a90 #00000000 none
menu color timeout	* #ffececec #00000000 none
menu color help		* #ff8a8a90 #00000000 none
menu color cmdline	* #ffececec #00000000 none
menu vshift 14
menu rows 10
menu helpmsgrow 15
# The command line must be at least one line from the bottom.
menu cmdlinerow 16
menu timeoutrow 16
menu tabmsgrow 18
menu tabmsg Press ENTER to start, or TAB to edit an entry
"""


def main():
    grub = os.path.join(BOOTLOADERS, "grub-pc")
    syslinux = os.path.join(BOOTLOADERS, "syslinux_common")
    render(splash(800, 600, 70), os.path.join(grub, "splash.png"), 800, 600)
    render(splash(640, 480, 40), os.path.join(syslinux, "splash.png"), 640, 480)
    os.makedirs(os.path.join(grub, "live-theme"), exist_ok=True)
    with open(os.path.join(grub, "live-theme", "theme.txt"), "w") as f:
        f.write(GRUB_THEME)
    with open(os.path.join(syslinux, "stdmenu.cfg"), "w") as f:
        f.write("menu clear\n" + STDMENU)
    print(os.path.normpath(BOOTLOADERS))


if __name__ == "__main__":
    main()
