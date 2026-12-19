#!/bin/bash
# Builds Unwritten OS's own packages, each folder here with a DEBIAN/control,
# into packages/out/. No root needed:
#   packages/build.sh
# A package that changes gets a new Version in its control file first: the
# archive never takes a file it has published already with other contents.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$HERE/out"
for dir in "$HERE"/*/; do
  [[ -f "$dir/DEBIAN/control" ]] || continue
  dpkg-deb --root-owner-group -Zxz --build "$dir" "$HERE/out/" | sed 's/^dpkg-deb: //'
done
