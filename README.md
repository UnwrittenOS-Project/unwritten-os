# Unwritten OS

A light Debian 13 ("trixie") system for old and new computers. Built with
Debian's own `live-build`; the ISO boots as a live system and installs with
Calamares.

**Status:** in development. The image has not been built and released yet.
For now it uses LXQt as a stand-in desktop; the desktop of Unwritten OS, based
on Cutefish, is being prepared in [`desktop/`](desktop/README.md).

Website: https://unwrittenos-project.github.io

## Build (needs root, about 4 GB of downloads and 10 GB of space)

```
sudo apt install live-build squashfs-tools xorriso
sudo ./build.sh
```

## Proprietary drivers

The image has no proprietary drivers, because most computers don't need them. Run
`unwritten-drivers` once, with internet: it asks which checks to run (or takes them
by name: `broadcom`, `nvidia`, `mac-fan`, `all`), checks the hardware and offers only
what that computer needs, downloaded from Debian's own non-free archive.

| Hardware | Driver (Debian package) | Without it |
|---|---|---|
| Broadcom Wi-Fi (e.g. MacBooks) | `broadcom-sta-dkms` | no Wi-Fi: use a cable or USB tethering once |
| NVIDIA graphics | `nvidia-driver` (checked with `nvidia-detect`) | free `nouveau` driver, slower |
| Apple computer fans | `mbpfan`, in the image but off until turned on here | the computer's own fan controller |

Why they are not in the image: Unwritten OS does not redistribute proprietary drivers.
Broadcom's licence, for example (section 2.3), makes whoever distributes the driver
defend and indemnify Broadcom. Each user gets them from Debian and accepts the vendor's
licence directly.

## What is where

| Path | What it is |
|---|---|
| `auto/`, `config/`, `build.sh` | The live-build configuration of the ISO |
| `config/includes.chroot/usr/local/bin/unwritten-drivers` | The drivers-on-request tool |
| [`desktop/`](desktop/README.md) | The desktop: a light fork of Cutefish, pinned and built in a chroot |
| [`brand/`](brand/README.md) | Logo, boot animation and contributors image, with the scripts that make them |

## Licence

Unwritten OS's own code and artwork are under the GNU General Public License,
version 3 ([LICENSE](LICENSE)). Our changes to Cutefish live in forks of its
repositories and keep Cutefish's BSD-3-Clause licence, so they can go back to it.

Unwritten OS is not affiliated with or endorsed by Debian, Cutefish, LXQt, Apple,
Broadcom or NVIDIA. Debian is a registered trademark of Software in the Public
Interest, Inc.
