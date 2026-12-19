#!/bin/bash
# Puts the desktop's packages where the live image build takes them from,
# config/packages.chroot/: the pinned Cutefish packages, checked against the
# pin's SHA256SUMS, with our own builds of the forked ones in their place.
# No root needed:
#   ./stage-iso.sh
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
PIN="$HERE/pin/2026-12-17"
OURS="$HERE/src/packaging/out/debian"
DEST="$HERE/../config/packages.chroot"

# Built by us, from our branches.
FORKED=(cutefish-compositor cutefish-settings)
# Not in Unwritten OS: the meta package and cutefish-release (it names the
# system "Cutefish OS"), desktop control for AI agents, a second web browser,
# Cutefish's installer (we use Calamares), a build-only package, and the
# boot splash (ours comes with the branding).
SKIP=(cutefish-desktop cutefish-release cutefish-computer-use cutefish-webkit
      cutefish-installer cutefish-ghostty-vt-dev cutefish-plymouth-theme)

(cd "$PIN" && sed 's#  .*/#  #' SHA256SUMS | sha256sum -c --quiet)

rm -rf "$DEST"
mkdir -p "$DEST"

for deb in "$PIN"/*.deb; do
  name="$(basename "$deb")"; name="${name%%_*}"
  for skip in "${SKIP[@]}" "${FORKED[@]}"; do
    [[ "$name" == "$skip" ]] && continue 2
  done
  cp "$deb" "$DEST/"
done

for name in "${FORKED[@]}"; do
  # The newest of our builds, never a debug symbols package.
  deb="$(ls -1 "$OURS/${name}"_*+unwritten*_amd64.deb 2>/dev/null | sort -V | tail -n1)"
  [[ -n "$deb" ]] || { echo "No +unwritten build of $name: run sudo ./build.sh" >&2; exit 1; }
  cp "$deb" "$DEST/"
done

# Our own packages (../packages), the newest build of each.
for dir in "$HERE"/../packages/*/; do
  [[ -f "$dir/DEBIAN/control" ]] || continue
  name="$(basename "$dir")"
  deb="$(ls -1 "$HERE/../packages/out/${name}"_*.deb 2>/dev/null | sort -V | tail -n1)"
  [[ -n "$deb" ]] || { echo "No build of $name: run packages/build.sh" >&2; exit 1; }
  cp "$deb" "$DEST/"
done

ls -1 "$DEST"
echo "$(ls -1 "$DEST" | wc -l) packages in config/packages.chroot"
