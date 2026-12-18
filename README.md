# Unwritten OS (draft)

A very light Debian 13 ("trixie") with LXQt, made for older laptops such as the
MacBook Air 2017. Built with Debian's own `live-build`; the ISO boots as a live
system and installs with Calamares.

## Build (needs root, about 4 GB of downloads and 10 GB of space)

```
sudo apt install live-build
sudo ./build.sh
```

## Proprietary drivers

The image has no proprietary drivers, because most computers don't need them. Run
`unwritten-drivers` once, with internet: it checks the hardware and offers only what
that computer needs, downloaded from Debian's own non-free archive.

| Hardware | Driver (Debian package) | Without it |
|---|---|---|
| Broadcom Wi-Fi (e.g. MacBooks) | `broadcom-sta-dkms` | no Wi-Fi: use a cable or USB tethering once |
| NVIDIA graphics | `nvidia-driver` (checked with `nvidia-detect`) | free `nouveau` driver, slower |

Why they are not in the image: Unwritten OS does not redistribute proprietary drivers.
Broadcom's licence, for example (section 2.3), makes whoever distributes the driver
defend and indemnify Broadcom. Each user gets them from Debian and accepts the vendor's
licence directly.

Unwritten OS is not affiliated with or endorsed by Debian, LXQt, Apple, Broadcom or NVIDIA.
