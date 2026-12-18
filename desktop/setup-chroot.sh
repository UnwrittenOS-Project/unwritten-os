#!/bin/bash
# Creates the Debian 13 (trixie) chroot that the Unwritten OS desktop is built in, so
# nothing is installed into the host system. Run once, as root:
#   sudo ./setup-chroot.sh
# Needs mmdebstrap and systemd-container on the host.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/chroot"
PIN="$HERE/pin/2026-12-17"

[[ $EUID -eq 0 ]] || { echo "Run it with sudo." >&2; exit 1; }
[[ ! -e "$ROOT" ]] || { echo "$ROOT already exists; remove it first to start over." >&2; exit 1; }
command -v mmdebstrap >/dev/null || { echo "Install mmdebstrap first." >&2; exit 1; }

# The pinned Cutefish packages must still match the checksums of the signed index.
(cd "$PIN" && sed 's#  .*/#  #' SHA256SUMS | sha256sum -c --quiet)

# Build tools and the Build-Depends of cutefish-compositor and settings
# (packaging/debian/*/debian/control), without the Cutefish packages, which
# come from the pin below.
DEPS=(
  ca-certificates git devscripts equivs debhelper cmake pkg-config
  libwayland-dev libwayland-bin wayland-protocols libseat-dev libdrm-dev
  libgbm-dev libegl-dev libgles-dev libxkbcommon-dev libinput-dev libudev-dev
  libpam0g-dev libpipewire-0.3-dev libspa-0.2-dev libsystemd-dev libharfbuzz-dev
  libfreetype-dev libfontconfig-dev libicu-dev libxcb1-dev libxcb-composite0-dev
  libxcb-xfixes0-dev libxcb-shape0-dev libxcb-sync-dev libcrypt-dev
  libexpat1-dev libxcursor-dev
)

mmdebstrap --variant=buildd --include="$(IFS=,; echo "${DEPS[*]}")" \
  --customize-hook='mkdir -p "$1/pin"' \
  --customize-hook="cp $PIN/cutefish-toolkit_*.deb $PIN/cutefish-framework_*.deb \"\$1/pin/\"" \
  --customize-hook='chroot "$1" sh -c "apt-get install --yes --no-install-recommends /pin/*.deb"' \
  --customize-hook='chroot "$1" git config --system --add safe.directory "*"' \
  trixie "$ROOT" http://deb.debian.org/debian

echo
echo "Chroot ready: $ROOT ($(du -sh "$ROOT" | cut -f1))"
