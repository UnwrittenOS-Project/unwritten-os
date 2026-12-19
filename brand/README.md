# Brand

The look of Unwritten OS: ink on a page, with a fountain-pen blue cursor, in
DejaVu Sans Mono like its sibling UnknownOS. Each script rebuilds its files.

| Script | Makes |
|---|---|
| `mark.py` | The W mark, cut across like UnknownOS's U and filled with lines of writing: `final/` (logo, avatar, favicons, profile banner) and `logo-ideas/w_sheet.html` |
| `boot.py` | The boot animation, a cursor typing the name: `out/unwritten_dark.mp4` (the chosen one) and `out/unwritten_light.mp4` |
| `contrib.py` | The contributors image, the W cut out of a page of names: `out/contributors.webp`; add names to `NAMES` |
| `wallpaper.py` | Wallpaper ideas in `wallpaper-ideas/sheet.html`; with `final`, the chosen one, blue ink spreading in the dark: `final/wallpaper.jpg` (3840x2160), which the live image puts in place of Cutefish's default |
| `plymouth.py` | The boot splash: the dark animation played by Plymouth (the name typed at the same times, then the cursor blinking while the system loads, and a disk password prompt), written to `config/includes.chroot/usr/share/plymouth/themes/unwritten/` |
| `bootmenu.py` | The live image's boot menus: the background with the mark and the name, for GRUB (800x600) and syslinux (640x480), and their colours, written to `config/bootloaders/` |
| `installer.py` | The installer's branding: Calamares with the name, the mark, our colours and a slide, Debian's settings with our branding, and the EFI directory kept as Debian's for Secure Boot, written to `config/includes.chroot/` |
| `logo.py` | The first, plain wordmark ideas: `logo-ideas/sheet.html` |

They need ImageMagick, ffmpeg and Google Chrome (headless, to draw the SVGs).
The website (UnwrittenOS-Project/unwrittenos-project.github.io) and the
organization profile take their copies from `final/` and `out/`.
