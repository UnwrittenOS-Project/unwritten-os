#!/bin/sh
# Usage: sudo ./build.sh personal|public
set -e
FLAVOUR="${1:-}"
case "$FLAVOUR" in personal|public) ;; *) echo "Usage: sudo $0 personal|public" >&2; exit 1 ;; esac
[ "$(id -u)" = 0 ] || { echo "Run it with sudo." >&2; exit 1; }
cd "$(dirname "$0")"
lb clean
FLAVOUR="$FLAVOUR" lb config
lb build
ISO="unknownos-desktop-$FLAVOUR-amd64.hybrid.iso"
sha256sum "$ISO" > "$ISO.sha256"
chown "${SUDO_UID:-0}:${SUDO_GID:-0}" "$ISO" "$ISO.sha256" build.log
cat "$ISO.sha256"
