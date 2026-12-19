# Side A for Arch Linux

This standalone package installs the album player, its [music guide](../../docs/music.md) and the MIT license. Run `side-a` to browse `~/Music` or `side-a "/path/to/Music"` to use another library. The command `term-albums` is a compatibility symlink. The package leaves your shell, terminal settings, shortcuts and desktop defaults alone.

## Build from a release

Use Arch Linux or a compatible distribution with `base-devel`. From this directory, review the [PKGBUILD](PKGBUILD) and run the following as your regular user.

```sh
makepkg -si
side-a
```

The recipe downloads just three files from the versioned GitHub release tag and checks their SHA-256 hashes. Python, mpv and FFmpeg provide playback and analysis. Open Side A in Kitty for inline cover art. The workspace's keyboard shortcuts apply only when its separate Kitty profile is installed.

If you also use the full workspace, a copy in `~/.local/bin` may take priority over the package's `term-albums`. Run `/usr/bin/side-a` to use the version managed by pacman.

## Maintainer checks

For a new release, update `pkgver`, reset `pkgrel` to 1 and review the three source files. From this checkout, use `./refresh.sh` to regenerate the checksums, package-source license and `.SRCINFO`. Run `./refresh.sh --check` to verify the recipe offline with the dependencies already installed. This builds in a temporary directory, indexes a synthetic FLAC, inspects all packaged files and tests the launcher. It leaves the installed system unchanged.

After publishing the corresponding upstream tag, verify the downloads with a fresh source cache. The AUR submission consists of `PKGBUILD`, `.SRCINFO` and `LICENSE`. Keep this repository's refresh tool, downloaded sources and built archives out of the AUR repository. See the [Arch packaging reference](https://man.archlinux.org/man/PKGBUILD.5.en) and [AUR submission guidelines](https://wiki.archlinux.org/title/AUR_submission_guidelines).
