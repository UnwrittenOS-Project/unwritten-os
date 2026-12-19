#!/bin/bash
# Puts our packages into the Unwritten OS APT archive and signs it: the
# desktop's, the same the ISO takes, from config/packages.chroot/ (fill it
# with desktop/stage-iso.sh first), and our own from packages/out/ (built by
# packages/build.sh). The archive is a checkout of
# UnwrittenOS-Project/apt, served by GitHub Pages; nothing is pushed here.
# No root needed; gpg asks for the archive key's passphrase:
#   repo/publish.sh                 # into ~/unwrittenos-apt
#   repo/publish.sh /path/to/apt    # into another checkout
#
# Every version ever published stays in the pool, so apt can always go back
# to one; apt takes the highest. A file once published never changes: a
# package built again gets a new version (+unwritten2), never the same name.
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd)"
ARCHIVE="$(cd "${1:-$HOME/unwrittenos-apt}" && pwd)"
KEY="${UNWRITTEN_ARCHIVE_KEY:-B29BFEA561AC3C28F2793D1E74427D12479E9A9E}"
SUITE=trixie
POOL="pool/main"
DIST="dists/$SUITE"

shopt -s nullglob
debs=("$HERE"/config/packages.chroot/*.deb "$HERE"/packages/out/*.deb)
(( ${#debs[@]} )) || { echo "No packages in config/packages.chroot: run desktop/stage-iso.sh first." >&2; exit 1; }
[[ -f "$ARCHIVE/unwritten-archive-keyring.gpg" ]] \
  || { echo "$ARCHIVE is not the archive checkout (no unwritten-archive-keyring.gpg)." >&2; exit 1; }

cd "$ARCHIVE"
mkdir -p "$POOL" "$DIST/main/binary-amd64"

added=0
for deb in "${debs[@]}"; do
  name="$(basename "$deb")"
  if [[ -e "$POOL/$name" ]]; then
    cmp -s "$deb" "$POOL/$name" \
      || { echo "$name is published already with other contents: give the new build a new version." >&2; exit 1; }
  else
    cp "$deb" "$POOL/$name"
    echo "added $name"
    added=$((added + 1))
  fi
done

# Paths in the index are relative to the archive's root, as apt asks for them.
apt-ftparchive packages "$POOL" > "$DIST/main/binary-amd64/Packages"
gzip -9nkf "$DIST/main/binary-amd64/Packages"
xz -9kf "$DIST/main/binary-amd64/Packages"

# The Release file lists what is in dists/, so the old one and its
# signatures go first, and the new one is written outside it.
rm -f "$DIST/Release" "$DIST/InRelease" "$DIST/Release.gpg"
release="$(mktemp)"
trap 'rm -f "$release"' EXIT
apt-ftparchive \
  -o APT::FTPArchive::Release::Origin="Unwritten OS" \
  -o APT::FTPArchive::Release::Label="Unwritten OS" \
  -o APT::FTPArchive::Release::Suite="$SUITE" \
  -o APT::FTPArchive::Release::Codename="$SUITE" \
  -o APT::FTPArchive::Release::Architectures="amd64" \
  -o APT::FTPArchive::Release::Components="main" \
  -o APT::FTPArchive::Release::Description="Unwritten OS desktop packages" \
  release "$DIST" > "$release"
cp "$release" "$DIST/Release"

gpg --local-user "$KEY" --digest-algo SHA512 --clearsign --output "$DIST/InRelease" "$DIST/Release"
gpg --local-user "$KEY" --digest-algo SHA512 --armor --detach-sign --output "$DIST/Release.gpg" "$DIST/Release"
gpg --no-default-keyring --keyring "$ARCHIVE/unwritten-archive-keyring.gpg" --verify "$DIST/InRelease" 2>/dev/null \
  || { echo "The signature does not check out against unwritten-archive-keyring.gpg." >&2; exit 1; }

echo "$added new, $(ls "$POOL" | wc -l) in the pool; signed with $KEY."
echo "Look it over, then commit and push $ARCHIVE."
