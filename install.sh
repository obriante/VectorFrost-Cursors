#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2027 VectorFrost contributors
# SPDX-License-Identifier: GPL-3.0-or-later
set -euo pipefail
shopt -s inherit_errexit
umask 077

die() { printf '%s\n' "$*" >&2; exit 1; }
mode=${1:-install}
(( $# <= 1 )) || die "Choose one action"
case $mode in
    --help|-h) echo 'Usage: ./install.sh [--check | --verify | --uninstall]'; exit 0 ;;
    install|--check|--verify|--uninstall) ;;
    *) die "Unknown option: $mode" ;;
esac
(( EUID != 0 )) || die "Run as your desktop user without sudo"
[[ $HOME == /* && $HOME != / ]] || die "Invalid home directory"
root=$(cd -- "$(dirname -- "$0")" && pwd -P)
command -v cmp >/dev/null || die "Install diffutils first"
command -v sha256sum >/dev/null || die "Install GNU coreutils first"

validate() {
    local resolved
    resolved=$(realpath -m -- "$1")
    [[ $resolved == "$1" && ! -L $1 ]] || die "Unsafe or linked path: $1"
}

name=VectorFrost-Cursors
targets=(.local/share/icons/VectorFrost-Cursors)
state="$HOME/.local/state/${name,,}/install.sha256"

validate "$state"
for rel in "${targets[@]}"; do validate "$HOME/$rel"; done

# Stream binary bytes directly. Bash variables cannot hold NUL bytes.
raw_digest() {
    local hex bytes='' i
    hex=$(sha256sum)
    hex=${hex%% *}
    [[ $hex =~ ^[0-9a-f]{64}$ ]] || die "Invalid SHA-256 digest"
    for ((i=0; i<64; i+=2)); do bytes+="\\x${hex:i:2}"; done
    printf '%b' "$bytes"
}

# Hash each entry using its relative path, mode and raw SHA-256 digest.
digest_tree() {
    local file=$1 rel=$2 bits child prefix=""
    bits=$(stat -c %f -- "$file")
    printf '%s\0%d\0' "$rel" "$((16#$bits))"
    if [[ -L $file ]]; then
        readlink -n -- "$file" | raw_digest
    elif [[ -f $file ]]; then
        raw_digest < "$file"
    elif [[ -d $file && -r $file && -x $file ]]; then
        raw_digest </dev/null
        if [[ $rel != . ]]; then prefix="$rel/"; fi
        for child in "$file"/*; do
            digest_tree "$child" "${prefix}${child##*/}"
        done
    else
        die "Unsupported or unreadable entry: $file"
    fi
}

fingerprint() (
    export LC_ALL=C
    shopt -s nullglob dotglob
    digest_tree "$1" . | sha256sum | cut -d ' ' -f1
)


work=$(mktemp -d "$HOME/.vectorfrost.XXXXXXXX")
created=()
cleanup() {
    local item
    for item in "${created[@]}"; do rm -rf -- "$item"; done
    rm -rf -- "$work"
}
trap cleanup EXIT
trap 'exit 1' HUP INT TERM

# Only the fixed installation targets are trusted, never paths from the record.
hashes=()
manifest() {
    local i
    for i in "${!targets[@]}"; do
        printf '%s  %s\n' "${hashes[i]}" "${targets[i]}"
    done
}

if [[ -e $state ]]; then
    [[ -f $state ]] || die "Invalid installation record"
    for rel in "${targets[@]}"; do
        actual=$(fingerprint "$HOME/$rel")
        hashes+=("$actual")
    done
    manifest > "$work/expected"
    cmp -s "$state" "$work/expected" || die "Modified files or invalid installation record. No changes made."
    if [[ $mode == --uninstall ]]; then
        for rel in "${targets[@]}"; do rm -rf -- "${HOME:?}/${rel:?}"; done
        rm -- "$state"
        echo "$name removed"
    else
        echo "$name verified"
    fi
    exit 0
fi
[[ $mode == install || $mode == --check ]] || die "No recorded installation"

for rel in "${targets[@]}"; do
    dest="$HOME/$rel"
    [[ ! -e $dest ]] || die "Already exists: $dest"
    echo "$dest"
    file="$work/stage/$rel"
    mkdir -p -- "${file%/*}"
    python3 -IB "$root/tools/cursors.py" "$file"
    python3 -IB "$root/tools/check_cursors.py" "$file"
done
if [[ $mode == --check ]]; then echo "Ready to install"; exit 0; fi

mkdir -p -- "${state%/*}"
for rel in "${targets[@]}"; do
    dest="$HOME/$rel"
    mkdir -p -- "${dest%/*}"
    file="$work/stage/$rel"
    if [[ -d $file ]]; then
        mkdir -- "$dest"
    else
        (set -C; : > "$dest")
    fi
    created+=("$dest")
    cp -aT -- "$file" "$dest"
    hash=$(fingerprint "$dest")
    hashes+=("$hash")
done
manifest > "$work/record"
(set -C; cat "$work/record" > "$state")
created+=("$state")
created=()
echo "$name installed"
