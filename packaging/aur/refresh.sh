#!/usr/bin/env bash
# Maintain the recipe from this checkout, even before publishing the release tag.
set -euo pipefail
cd -- "$(dirname -- "$0")"
case ${1:-} in
    ""|--check) ;;
    *) echo "Usage: $0 [--check]" >&2; exit 2 ;;
esac

root=$(cd ../.. && pwd)
work=$(mktemp -d "$PWD/.build.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
cp PKGBUILD "$work"
cd "$work"
# shellcheck source=/dev/null
source ./PKGBUILD
export SRCDEST="$work/sources" BUILDDIR="$work" PKGDEST="$work"
mkdir "$SRCDEST"
# shellcheck disable=SC2154  # source array and _raw come from PKGBUILD
for file in "${source[@]}"; do
    relative=${file#*"::$_raw"/}
    cp -- "$root/$relative" "$SRCDEST/${file%%::*}"
done

if [[ ${1:-} == --check ]]; then
    makepkg --printsrcinfo | diff -u ../.SRCINFO -
    makepkg --check --nosign --nocolor
    archive=$(makepkg --packagelist)
    mkdir unpacked
    bsdtar -xf "$archive" -C unpacked
    cd unpacked
    find . ! -type d ! -name .PKGINFO ! -name .BUILDINFO ! -name .MTREE -printf '%P\n' | \
        LC_ALL=C sort | diff -u <(printf '%s\n' \
            usr/bin/side-a usr/bin/term-albums usr/share/doc/side-a/music.md usr/share/licenses/side-a/LICENSE) -
    test "$(readlink usr/bin/term-albums)" = side-a
    cmp usr/bin/side-a "$root/bin/term-albums"
    cmp usr/share/doc/side-a/music.md "$root/docs/music.md"
    cmp usr/share/licenses/side-a/LICENSE "$root/LICENSE"
    usr/bin/term-albums --help >/dev/null
    echo "Standalone package passed."
else
    updpkgsums --nocolor
    makepkg --printsrcinfo >.SRCINFO
    cp PKGBUILD .SRCINFO ..
    cp "$root/LICENSE" ../LICENSE
fi
