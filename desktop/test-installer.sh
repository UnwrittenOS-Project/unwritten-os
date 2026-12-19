#!/bin/bash
# Builds the working tree of src/cutefish-installer with its tests, inside the
# chroot, and runs those whose names match. Run as root:
#   sudo ./test-installer.sh          # all of them
#   sudo ./test-installer.sh Brand    # the tests with "Brand" in their names
# The first run installs GoogleTest, D-Bus and the list of locales into the
# chroot.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/chroot"
FILTER="${1:-}"

[[ $EUID -eq 0 ]] || { echo "Run it with sudo." >&2; exit 1; }
[[ -d "$ROOT" ]] || { echo "No chroot yet: run sudo ./setup-chroot.sh first." >&2; exit 1; }

systemd-nspawn --quiet --directory="$ROOT" --bind="$HERE/src:/src" \
  --setenv=FILTER="$FILTER" /bin/bash -euo pipefail -c '
    if ! dpkg -s libgtest-dev dbus-daemon locales >/dev/null 2>&1; then
      apt-get update -qq
      apt-get install --yes --no-install-recommends libgtest-dev dbus-daemon locales
    fi
    cmake -S /src/cutefish-installer -B /src/build/installer-tests \
      -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=RelWithDebInfo >/dev/null
    cmake --build /src/build/installer-tests --parallel "$(nproc)"
    scratch="$(mktemp -d)"
    mkdir -m 700 "$scratch/home" "$scratch/runtime"
    # A session bus of their own, for the tests that talk to a fake logind.
    LANG=en_US.UTF-8 HOME="$scratch/home" XDG_RUNTIME_DIR="$scratch/runtime" \
      dbus-run-session -- ctest --test-dir /src/build/installer-tests ${FILTER:+-R "$FILTER"} --output-on-failure
  ' && status=0 || status=$?

# Give the build back to the user who ran sudo.
chown -R "${SUDO_UID:-0}:${SUDO_GID:-0}" "$HERE/src/build"
exit $status
