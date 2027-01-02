<!-- SPDX-FileCopyrightText: 2026-2027 VectorFrost contributors -->
<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# VectorFrost Cursors

[![Version v1.0.0](https://img.shields.io/badge/version-v1.0.0-126E78)](https://github.com/obriante/VectorFrost-Cursors/tree/v1.0.0) [![Verification](https://github.com/obriante/VectorFrost-Cursors/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/obriante/VectorFrost-Cursors/actions/workflows/verify.yml) [![License GPL-3.0-or-later](https://img.shields.io/badge/license-GPL--3.0--or--later-147D72)](LICENSE)

Xcursor pointers in eight sizes from 16 to 96 pixels, with 114 names and animated wait and progress indicators.

![VectorFrost Cursors preview](screenshots/cover.png)

![Cursor sampler displaying twelve installed VectorFrost Xcursor shapes at 48 pixels.](screenshots/cursors.png)

Cursor sampler displaying twelve installed VectorFrost Xcursor shapes at 48 pixels. Captured in an Arch Linux VM running GNOME Classic 51.2 with the full VectorFrost profile.

## Install from a ZIP

On the [Releases page](https://github.com/obriante/VectorFrost-Cursors/releases), choose `VectorFrost-Cursors-1.0.0.zip` and its matching `.sha256` file when available. The **Source code** downloads use the project layout. For a source installation, follow the Arch Linux instructions below instead.

1. In the download directory, run `sha256sum -c VectorFrost-Cursors-1.0.0.zip.sha256`. Continue only if it reports `OK`.
2. Save the output of `gsettings get org.gnome.desktop.interface cursor-theme`. Stop if `~/.local/share/icons/VectorFrost-Cursors` exists or the path contains a symbolic link.
3. Extract the ZIP directly into `~/.local/share/icons/`. The archive contains the `VectorFrost-Cursors/` directory.
4. Run `gsettings set org.gnome.desktop.interface cursor-theme VectorFrost-Cursors` as your desktop user.

The ZIP includes rendered cursors. Keep the Adwaita cursors installed for fallbacks. On Arch Linux the package is `adwaita-cursors`. Sign out and back in if existing applications retain the previous pointer.

To remove the ZIP installation, restore your previous theme settings and move only `~/.local/share/icons/VectorFrost-Cursors` to the Trash. Choose one installation method per component.

## Installation

Use the included installer with a regular account and the default home directory layout.

### Prerequisites

Use an up-to-date Arch system and Git with SHA-256 repository support. `git clone` downloads the project and `cd` opens its directory. Skip those two steps if you already have the checkout open. Run `pacman` to install the required packages. The `--needed` flag skips up-to-date packages. Only package installation needs sudo.

```bash
git clone --branch v1.0.0 --single-branch https://github.com/obriante/VectorFrost-Cursors.git
cd VectorFrost-Cursors
sudo pacman -S --needed python python-cairo libxcursor bash coreutils diffutils adwaita-cursors
```

### Run the installer

Builds and validates the cursor theme, then installs it with its aliases. Run the Bash installer from the checkout as your desktop user. It uses Bash and `sha256sum` from GNU coreutils. Run the commands below to check for conflicts, install the component and verify the result.

```bash
./install.sh --check
./install.sh
./install.sh --verify
```

Keep the checkout for removal. Running the installer again verifies the existing installation. The installation record is stored in `~/.local/state/vectorfrost-cursors/install.sha256`. If a target already exists, resolve the conflict before retrying.

### Verification

Follow [Activate](#activate). Record the previous cursor theme first. Sign out and back in if needed, then move the pointer over a link and a text field.

## Dependencies

The install command combines build and runtime requirements. Use the test packages when running checks locally.

| Role | Packages |
|---|---|
| Runtime | adwaita-cursors |
| Build | python, python-cairo, libxcursor, bash, coreutils, diffutils |
| Additional test packages | None |

## Activate

The GNOME activation command uses `gsettings` from `glib2` and the interface schema from `gsettings-desktop-schemas`.

Run `gsettings set org.gnome.desktop.interface cursor-theme VectorFrost-Cursors`. Restore your previous theme before removal.

## Uninstall

Close the component and undo any activation changes or shortcuts you added. Run `./install.sh --uninstall` from the checkout. Removal stops if managed content has changed. Keep your edits separately and restore the installed version before retrying. System packages stay installed.

## Testing

From the project root, run these checks with the listed dependencies installed. Use a new CursorTest folder for the rendered sample and remove it after validation.

```bash
python3 -IB tools/cursors.py CursorTest
python3 -IB tools/check_cursors.py CursorTest
```

GitHub Actions tests installation, verification and removal in an isolated home. Check desktop activation in your GNOME session.

## Author and license

[Orazio Briante](AUTHOR)

Copyright © 2026–2027 VectorFrost contributors.

Original VectorFrost Cursors material is available under the GNU General Public License, version 3 or any later version, without warranty. See [LICENSE](LICENSE) for the full terms. External applications, libraries, plugins and third-party elements visible in the screenshot retain their respective licenses.
