# UnknownOS Desktop (draft)

A very light Debian 13 ("trixie") with LXQt, made for older laptops such as the
MacBook Air 2017. Built with Debian's own `live-build`; the ISO boots as a live
system and installs with Calamares.

## Build (needs root, about 4 GB of downloads and 10 GB of space)

```
sudo apt install live-build
sudo ./build.sh personal   # or: public
```

## Two flavours

- **personal**: includes the Broadcom Wi-Fi driver (`broadcom-sta-dkms`), so Wi-Fi works
  on a MacBook right away. **Never publish this image.**
- **public**: without that driver. Run `uos-broadcom-wifi` once, with internet over a cable
  or USB tethering, to get it from Debian.

Why: the driver's licence (Broadcom Software License Agreement, section 2.3) lets anyone
redistribute it unmodified, but makes the distributor defend and indemnify Broadcom against
third-party claims. We don't take that on for a public download.

UnknownOS Desktop is not affiliated with or endorsed by Debian, LXQt or Apple.
