#!/usr/bin/env python3
# Unwritten OS boot splash: the dark boot animation (boot.py) played by
# Plymouth's script plugin. The cursor blinks, types "Unwritten OS" at the
# animation's own key times, then blinks for as long as the system loads.
# A disk password is asked for on the line below, in the same look.
# Writes the theme into the live image's tree:
#   python3 brand/plymouth.py
import os
import shutil
import subprocess

from boot import ADVANCE, BLINK, FONT, LOOKS, NAME, PT, TYPE_END, TYPE_START, times

HERE = os.path.dirname(os.path.abspath(__file__))
THEME = os.path.join(HERE, "..", "config", "includes.chroot", "usr", "share", "plymouth", "themes", "unwritten")
LOOK = LOOKS["dark"]

# The animation is drawn for 1920x1080; the script scales it to the screen.
ADV = ADVANCE * PT
LINE_W = round((len(NAME) + 1) * ADV)
LINE_H = round(PT * 1.3)
BASE = round(PT * 1.0)            # the baseline inside a line image
CAP = PT * 0.73
PROMPT_PT = 34


def rgb(c):
    return f"rgb{c}"


def text_image(path, text, pt, colour, width, height, baseline):
    subprocess.run(["magick", "-size", f"{width}x{height}", "xc:none", "-font", FONT,
                    "-pointsize", str(pt), "-fill", rgb(colour), "-annotate", f"+0+{baseline}", text,
                    "-strip", f"PNG32:{path}"], check=True)


def block(path, width, height, colour):
    subprocess.run(["magick", "-size", f"{width}x{height}", f"xc:{rgb(colour)}", "-strip",
                    f"PNG32:{path}"], check=True)


SCRIPT = """# Unwritten OS boot splash, made by brand/plymouth.py: edit that, not this.
# The dark boot animation: the cursor blinks, types the name, and blinks
# while the system loads. Drawn for 1920x1080 and scaled to the screen.

Window.SetBackgroundTopColor({bg});
Window.SetBackgroundBottomColor({bg});

scale = Math.Min(Window.GetWidth() / 1920, Window.GetHeight() / 1080);
fun Scaled(image) {{
    return image.Scale(Math.Int(image.GetWidth() * scale + 0.5), Math.Int(image.GetHeight() * scale + 0.5));
}}

# Where the line of text sits: centred, as in the animation.
line.x = Window.GetX() + (Window.GetWidth() - {line_w} * scale) / 2;
line.y = Window.GetY() + Window.GetHeight() / 2 - {base} * scale + {pt} * 0.36 * scale;

count = {count};
{times}
for (i = 1; i <= count; i++)
    text[i] = Scaled(Image("text-" + i + ".png"));
text_sprite = Sprite();
text_sprite.SetPosition(line.x, line.y, 1);
text_sprite.SetOpacity(0);

cursor_sprite = Sprite(Scaled(Image("cursor.png")));
cursor_top = line.y + ({base} - {cap}) * scale;

# The disk password, on the line below: a prompt, a dot for each character.
prompt_sprite = Sprite(Scaled(Image("prompt.png")));
prompt_sprite.SetPosition(line.x, line.y + {line_h} * scale * 1.2, 1);
prompt_sprite.SetOpacity(0);
bullet_image = Scaled(Image("bullet.png"));
bullets_shown = 0;
asking = 0;

fun ShowBullets(n) {{
    for (i = 0; i < n || i < bullets_shown; i++) {{
        if (!bullet_sprite[i]) {{
            bullet_sprite[i] = Sprite(bullet_image);
            bullet_sprite[i].SetPosition(line.x + i * bullet_image.GetWidth() * 1.8,
                                         line.y + {line_h} * scale * 1.2 + {prompt_h} * scale * 1.3, 1);
        }}
        if (i < n) bullet_sprite[i].SetOpacity(1);
        else bullet_sprite[i].SetOpacity(0);
    }}
    bullets_shown = n;
}}

fun DisplayPassword(prompt, bullets) {{
    asking = 1;
    prompt_sprite.SetOpacity(1);
    ShowBullets(bullets);
}}

fun DisplayNormal() {{
    asking = 0;
    prompt_sprite.SetOpacity(0);
    ShowBullets(0);
}}

Plymouth.SetDisplayPasswordFunction(DisplayPassword);
Plymouth.SetDisplayNormalFunction(DisplayNormal);

# Plymouth calls this 50 times a second.
frame = 0;
fun Refresh() {{
    frame++;
    t = frame / 50;
    typed = 0;
    for (i = 1; i <= count; i++)
        if (times[i] <= t) typed = i;
    if (typed > 0) {{
        text_sprite.SetImage(text[typed]);
        text_sprite.SetOpacity(1);
    }}
    # Lit while typing, blinking before and after.
    if ((t >= {type_start} && t < {type_end}) || Math.Int(t / {blink}) % 2 == 0)
        cursor_sprite.SetOpacity(1);
    else
        cursor_sprite.SetOpacity(0);
    cursor_sprite.SetPosition(line.x + (typed * {adv} + {adv} * 0.12) * scale, cursor_top, 2);
}}

Plymouth.SetRefreshFunction(Refresh);
"""

PLYMOUTH = """[Plymouth Theme]
Name=Unwritten OS
Description=A cursor types the name, and blinks while the system loads.
ModuleName=script

[script]
ImageDir=/usr/share/plymouth/themes/unwritten
ScriptFile=/usr/share/plymouth/themes/unwritten/unwritten.script
"""


def main():
    shutil.rmtree(THEME, ignore_errors=True)
    os.makedirs(THEME)
    for i in range(1, len(NAME) + 1):
        text_image(os.path.join(THEME, f"text-{i}.png"), NAME[:i], PT, LOOK["ink"], LINE_W, LINE_H, BASE)
    block(os.path.join(THEME, "cursor.png"), round(ADV * 0.76), round(CAP + PT * 0.1), LOOK["cursor"])
    prompt_h = round(PROMPT_PT * 1.3)
    text_image(os.path.join(THEME, "prompt.png"), "Disk password", PROMPT_PT, LOOK["ink"],
               round(PROMPT_PT * ADVANCE * 14), prompt_h, round(PROMPT_PT * 1.0))
    block(os.path.join(THEME, "bullet.png"), round(PROMPT_PT * 0.45), round(PROMPT_PT * 0.45), LOOK["cursor"])

    bg = ", ".join(f"{v / 255:.3f}" for v in LOOK["bg"])
    script = SCRIPT.format(
        bg=bg, line_w=LINE_W, line_h=LINE_H, base=BASE, cap=f"{CAP:.1f}", pt=PT, adv=f"{ADV:.2f}",
        count=len(NAME), type_start=f"{TYPE_START:.3f}", type_end=f"{TYPE_END:.3f}", blink=BLINK,
        prompt_h=prompt_h,
        times="\n".join(f"times[{i + 1}] = {t:.3f};" for i, t in enumerate(times)))
    with open(os.path.join(THEME, "unwritten.script"), "w") as f:
        f.write(script)
    with open(os.path.join(THEME, "unwritten.plymouth"), "w") as f:
        f.write(PLYMOUTH)
    print(os.path.normpath(THEME))


if __name__ == "__main__":
    main()
