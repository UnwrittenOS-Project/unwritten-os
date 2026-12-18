#!/bin/bash
# Builds the Debian packages of our forks inside the chroot, from the
# committed HEAD of each checkout in src/. Run as root:
#   sudo ./build.sh                       # cutefish-compositor and settings
#   sudo ./build.sh cutefish-compositor   # just this one
# The .deb files land in src/packaging/out/debian/, versioned ...+unwritten1
# so they sort after the Cutefish packages of the same commit.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/chroot"

[[ $EUID -eq 0 ]] || { echo "Run it with sudo." >&2; exit 1; }
[[ -d "$ROOT" ]] || { echo "No chroot yet: run sudo ./setup-chroot.sh first." >&2; exit 1; }
(( $# )) || set -- cutefish-compositor settings

systemd-nspawn --quiet --directory="$ROOT" --bind="$HERE/src:/src" \
  --chdir=/src/packaging debian/build.sh --snapshot --suffix unwritten1 "$@"

# Give the results back to the user who ran sudo.
chown -R "${SUDO_UID:-0}:${SUDO_GID:-0}" "$HERE/src/packaging/out"
ls -1 "$HERE/src/packaging/out/debian/"*.deb
