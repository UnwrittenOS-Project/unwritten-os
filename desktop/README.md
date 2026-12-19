# Desktop

The desktop of Unwritten OS: a light fork of the
[Cutefish](https://github.com/cutefishos) desktop. We fork only the
repositories we change and take everything else from Cutefish's own packages,
pinned to a build that is known to work. Fixes go back to Cutefish as pull
requests.

## Layout

| Path | What it is |
|---|---|
| `src/cutefish-compositor` | Our fork of the compositor, branch `unwritten` |
| `src/settings` | Our fork of System Settings, branch `unwritten` |
| `src/packaging` | Cutefish's Debian packaging, branch `unwritten` |
| `src/cutefish` | Cutefish's workspace and docs, for reference |
| `pin/2026-12-17` | Every Cutefish package of that nightly, checked against its signed index |
| `chroot/` | The Debian 13 build chroot, made by `setup-chroot.sh` |

Each `unwritten` branch starts at the commit the pinned nightly was built
from, so our builds match the pinned toolkit and framework. Cutefish's
repositories are the `upstream` remote.

## Building

```shell
sudo apt install mmdebstrap systemd-container
sudo ./setup-chroot.sh
sudo ./build.sh
```

`sudo ./test.sh` builds the compositor's working tree with its tests in the
chroot and runs the keyboard and shortcut tests; give it test names, such as
`'xkb_tracker_test|input_test'`, to run others. It runs them without
upstream's `tests/isolate.py`, which guards a desktop session the chroot does
not have.

`sudo ./test-settings.sh` does the same for the Settings app's working tree,
running the About page's tests; give it another part of a test name to run
others.

`./stage-iso.sh` puts the desktop into the live image: the pinned packages,
checked, with our `+unwritten` builds in place of the forked ones, go to
`config/packages.chroot/`, where the image build takes them from.

## Licence

Changes to Cutefish's repositories stay under their BSD-3-Clause licence, so
they can go back upstream. Code of our own is GPL-3.0. Cutefish's name and
logo are theirs: a public release of Unwritten OS drops them.
