#!/usr/bin/env python3
# Unwritten OS installer branding for Calamares: the name, the mark, our
# colours and a slide shown while the system is copied, in place of Debian's.
# Writes into the live image's tree:
#   python3 brand/installer.py
import os
import subprocess

import bootmenu

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "config", "includes.chroot")
BRANDING = os.path.join(ROOT, "etc", "calamares", "branding", "unwritten")
FINAL = os.path.join(HERE, "final")

BRANDING_DESC = """# Unwritten OS branding for Calamares, made by brand/installer.py.
---
componentName:  unwritten

welcomeStyleCalamares: true
welcomeExpandingLogo: true
windowExpanding: normal
windowSize: 800px,580px
windowPlacement: center

strings:
    productName:         Unwritten OS
    shortProductName:    Unwritten OS
    version:             Development
    shortVersion:        Development
    versionedName:       Unwritten OS
    shortVersionedName:  Unwritten OS
    # GRUB's menu names the system after this. Its EFI directory stays
    # "debian" (modules/bootloader.conf), for Secure Boot.
    bootloaderEntryName: Unwritten OS
    productUrl:          https://unwrittenos-project.github.io/
    supportUrl:          https://github.com/UnwrittenOS-Project/unwritten-os/issues
    knownIssuesUrl:      https://github.com/UnwrittenOS-Project/unwritten-os/issues
    releaseNotesUrl:     https://unwrittenos-project.github.io/#status
    donateUrl:           https://unwrittenos-project.github.io/

sidebar: widget
navigation: widget

images:
    productLogo:         "logo.png"
    productIcon:         "logo.png"
    productWelcome:      "welcome.png"

slideshow:               "show.qml"
slideshowAPI: 2

style:
   SidebarBackground:        "#0b0b0d"
   SidebarText:              "#ececec"
   SidebarTextCurrent:       "#0b0b0d"
   SidebarBackgroundCurrent: "#7aa2ff"
"""

SHOW_QML = """/* Unwritten OS installer slide, made by brand/installer.py. */
import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    Slide {
        Rectangle {
            anchors.fill: parent
            color: "#0b0b0d"
        }
        Image {
            id: slide
            source: "slide.png"
            width: 467; height: 280
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: slide.horizontalCenter
            anchors.top: slide.bottom
            text: qsTr("Unwritten OS is being written to your disk.<br/>"+
                  "The rest is automatic and takes a few minutes.")
            color: "#ececec"
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }
}
"""

# Debian's settings.conf with our branding.
SETTINGS = """# Unwritten OS: Debian's Calamares settings (calamares-settings-debian),
# with our branding, and unwritten-sources in place of sources-final, which
# leaves out contrib and non-free (the step is in config/includes.chroot:
# usr/lib/calamares/modules/unwritten-sources). Made by brand/installer.py.
---
modules-search: [ local, /usr/lib/calamares/modules ]
oem-setup: false
disable-cancel: false
disable-cancel-during-exec: false
quit-at-end: false

sequence:
- show:
  - welcome
  - locale
  - keyboard
  - partition
  - users
  - summary
- exec:
  - partition
  - mount
  - unpackfs
  - luksbootkeyfile
  - dpkg-unsafe-io
  - sources-media
  - machineid
  - fstab
  - locale
  - keyboard
  - localecfg
  - users
  - displaymanager
  - networkcfg
  - hwclock
  - services-systemd
  - bootloader-config
  - grubcfg
  - bootloader
  - packages
  - plymouthcfg
  - initramfscfg
  - initramfs
  - dpkg-unsafe-io-undo
  - sources-media-unmount
  - unwritten-sources
  - umount
- show:
  - finished

branding: unwritten
prompt-install: false
dont-chroot: false
"""

# Debian's bootloader.conf, with the EFI directory kept as Debian's: its
# signed GRUB, which Secure Boot needs, has /EFI/debian built in and looks
# for its configuration there only.
BOOTLOADER = """# Unwritten OS: Debian's bootloader.conf (calamares-settings-debian), with
# the EFI directory kept as "debian". Debian's signed GRUB, which Secure Boot
# needs, has /EFI/debian built in as its prefix and finds its grub.cfg only
# there (grub2 debian/build-efi-images: grub-mkimage -p "/EFI/$efi_vendor").
# Made by brand/installer.py.
---
efiBootLoader: "grub"
efiBootloaderId: "debian"
kernel: "/vmlinuz-linux"
img: "/initramfs-linux.img"
fallback: "/initramfs-linux-fallback.img"
timeout: "10"
grubInstall: "grub-install"
grubMkconfig: "grub-mkconfig"
grubCfg: "/boot/grub/grub.cfg"
grubProbe: "grub-probe"
efiBootMgr: "efibootmgr"
installEFIFallback: true
"""

LAUNCHER = """[Desktop Entry]
Type=Application
Version=1.0
Name=Install Unwritten OS
GenericName=Installer
Exec=calamares-install-debian
Comment=Install Unwritten OS on this computer
Keywords=calamares;system;install;installer
Icon=unwritten-os
Terminal=false
Categories=Qt;System;
StartupWMClass=calamares
StartupNotify=True
"""


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def main():
    os.makedirs(BRANDING, exist_ok=True)
    write(os.path.join(BRANDING, "branding.desc"), BRANDING_DESC)
    write(os.path.join(BRANDING, "show.qml"), SHOW_QML)
    subprocess.run(["magick", os.path.join(FINAL, "logo-512.png"), "-resize", "256x256", "-strip",
                    os.path.join(BRANDING, "logo.png")], check=True)
    # The welcome page: the profile banner, the mark and the name.
    subprocess.run(["magick", os.path.join(FINAL, "banner.png"), "-resize", "457x", "-strip",
                    os.path.join(BRANDING, "welcome.png")], check=True)
    # The slide: the boot menu's background, without a menu.
    bootmenu.render(bootmenu.splash(800, 480, 70), os.path.join(BRANDING, "slide.png"), 800, 480)
    write(os.path.join(ROOT, "etc", "calamares", "settings.conf"), SETTINGS)
    write(os.path.join(ROOT, "etc", "calamares", "modules", "bootloader.conf"), BOOTLOADER)
    write(os.path.join(ROOT, "usr", "share", "applications", "calamares-install-debian.desktop"), LAUNCHER)
    print(os.path.normpath(BRANDING))


if __name__ == "__main__":
    main()
