#!/bin/bash
# Builds the working tree of src/settings with its tests, inside the chroot,
# and runs those whose names match. Run as root:
#   sudo ./test-settings.sh            # the About page's tests
#   sudo ./test-settings.sh Keyboard   # the tests with "Keyboard" in their names
# The first run installs GoogleTest and D-Bus into the chroot.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/chroot"
FILTER="${1:-AboutPage}"

[[ $EUID -eq 0 ]] || { echo "Run it with sudo." >&2; exit 1; }
[[ -d "$ROOT" ]] || { echo "No chroot yet: run sudo ./setup-chroot.sh first." >&2; exit 1; }

systemd-nspawn --quiet --directory="$ROOT" --bind="$HERE/src:/src" \
  --setenv=FILTER="$FILTER" /bin/bash -euo pipefail -c '
    if ! dpkg -s libgtest-dev dbus-daemon >/dev/null 2>&1; then
      apt-get update -qq
      apt-get install --yes --no-install-recommends libgtest-dev dbus-daemon
    fi
    cmake -S /src/settings -B /src/build/settings-tests \
      -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=RelWithDebInfo >/dev/null
    cmake --build /src/build/settings-tests --parallel "$(nproc)" \
      --target settings-logic-tests settings-scenario-tests
    # Each test gets its own session bus from the tests'"'"' launcher, and a
    # fresh home and runtime directory from here. The language is a session'"'"'s:
    # without one ICU sorts as POSIX, every capital before every small letter.
    scratch="$(mktemp -d)"
    mkdir -m 700 "$scratch/home" "$scratch/runtime"
    LANG=en_US.UTF-8 HOME="$scratch/home" XDG_RUNTIME_DIR="$scratch/runtime" \
      ctest --test-dir /src/build/settings-tests -L "logic|scenario" -R "$FILTER" --output-on-failure
  ' && status=0 || status=$?

# Give the build back to the user who ran sudo.
chown -R "${SUDO_UID:-0}:${SUDO_GID:-0}" "$HERE/src/build"
exit $status
