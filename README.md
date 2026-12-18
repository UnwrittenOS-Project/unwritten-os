# UnknownOS Desktop (draft)

A very light Debian 13 ("trixie") with LXQt, made for older laptops such as the
MacBook Air 2017. Built with Debian's own `live-build`; the ISO boots as a live
system and installs with Calamares.

## Build (needs root, about 4 GB of downloads and 10 GB of space)

```
sudo apt install live-build
sudo ./build.sh
```

## Broadcom Wi-Fi (MacBooks and some other laptops)

The image has no proprietary Wi-Fi driver, because most computers don't need one.
On a computer with a Broadcom card that needs it, connect to the internet over a cable
or USB tethering and run `uos-broadcom-wifi` once: it gets the driver from Debian.

The driver is not shipped in the image because its licence (Broadcom Software License
Agreement, section 2.3) makes whoever distributes it defend and indemnify Broadcom.

UnknownOS Desktop is not affiliated with or endorsed by Debian, LXQt or Apple.
