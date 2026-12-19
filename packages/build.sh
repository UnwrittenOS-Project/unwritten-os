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
  name="$(sed -n 's/^Package: //p' "$dir/DEBIAN/control")"
  version="$(sed -n 's/^Version: //p' "$dir/DEBIAN/control")"
  arch="$(sed -n 's/^Architecture: //p' "$dir/DEBIAN/control")"
  # A version built once is that file for good, byte for byte.
  if [[ -e "$HERE/out/${name}_${version}_${arch}.deb" ]]; then
    echo "${name} ${version} is built already"
    continue
  fi
  # Times inside the package from the last commit of its folder.
  SOURCE_DATE_EPOCH="$(git -C "$dir" log -1 --format=%ct -- . 2>/dev/null || true)"
  export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(date +%s)}"
  dpkg-deb --root-owner-group -Zxz --build "$dir" "$HERE/out/" | sed 's/^dpkg-deb: //'
done
