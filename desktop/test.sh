#!/bin/bash
# Builds the working tree of src/cutefish-compositor with its tests, inside
# the chroot, and runs the keyboard tests. Run as root:
#   sudo ./test.sh                  # the keyboard tests
#   sudo ./test.sh 'xkb_tracker_test|input_test'   # just these tests
# The first run installs GoogleTest and D-Bus into the chroot.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$HERE/chroot"
TESTS="${1:-xkb_tracker_test|keyboard_settings_test|key_translator_test|input_test|accelerator_test}"

[[ $EUID -eq 0 ]] || { echo "Run it with sudo." >&2; exit 1; }
[[ -d "$ROOT" ]] || { echo "No chroot yet: run sudo ./setup-chroot.sh first." >&2; exit 1; }

# The test names double as make targets.
TARGETS="$(tr "|" " " <<< "$TESTS")"

systemd-nspawn --quiet --directory="$ROOT" --bind="$HERE/src:/src" \
  --setenv=TARGETS="$TARGETS" /bin/bash -euo pipefail -c '
    if ! dpkg -s libgtest-dev dbus-daemon >/dev/null 2>&1; then
      apt-get update -qq
      apt-get install --yes --no-install-recommends libgtest-dev dbus-daemon
    fi
    cmake -S /src/cutefish-compositor -B /src/build/compositor-tests \
      -DBUILD_TESTING=ON -DCMAKE_BUILD_TYPE=RelWithDebInfo >/dev/null
    cmake --build /src/build/compositor-tests --parallel "$(nproc)" --target $TARGETS
    # Upstream runs each test through tests/isolate.py, which keeps it away
    # from a running desktop session; the chroot has none, so the tests run
    # directly, with a fresh home and runtime directory of their own.
    failed=()
    for test in $TARGETS; do
      scratch="$(mktemp -d)"
      mkdir -m 700 "$scratch/home" "$scratch/runtime"
      echo "=== $test"
      if HOME="$scratch/home" XDG_RUNTIME_DIR="$scratch/runtime" \
          dbus-run-session -- "/src/build/compositor-tests/tests/$test" --gtest_brief=1; then
        echo "=== $test: PASSED"
      else
        echo "=== $test: FAILED"
        failed+=("$test")
      fi
      rm -rf "$scratch"
    done
    if (( ${#failed[@]} )); then
      echo "Failed: ${failed[*]}"
      exit 1
    fi
    echo "All passed: $TARGETS"
  ' && status=0 || status=$?

# Give the build back to the user who ran sudo.
chown -R "${SUDO_UID:-0}:${SUDO_GID:-0}" "$HERE/src/build"
exit $status
