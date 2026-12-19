# Nightdesk

A Linux workspace built around Kitty. Open a project with your code, files and shell side by side. Preview a document, save the layout, then put on a full album while you work.

[Install](#install) · [Shortcuts](docs/keys.md) · [File previews](docs/yazi.md) · [Side A](docs/music.md) · [Screenshots](#screenshots) · [MIT](LICENSE)

![Nightdesk with the shortcut guide on the left, Yazi and a shell on the right, and a row of tabs along the bottom](docs/images/workspace.png)

## Start with a project

Run `term-workspace` from a project directory. Codex opens on the left, with Yazi and Fish on the right. Use **Ctrl+Shift+Z** to give one pane the whole window, then press it again to bring the others back.

The bottom bar shows the shortcuts that fit beside your tabs. **Ctrl+Shift+Space** opens the [searchable guide](docs/keys.md).

| Hold Ctrl+Shift | Action |
| --- | --- |
| **L** / **Alt+L** | Open a workspace here or choose a project |
| **G** / **F4** | Start Codex or resume a conversation |
| **Y** | Browse files and preview images, audio, video, PDFs and Office documents |
| **F** / **O** | Find a file or open the folder on the desktop |
| **M** / **B** | Edit in Neovim or check system resources with btop |
| **K** / **X** | Choose an SSH alias or browse optional clipboard history |
| **S** / **Alt+S** | Save a Kitty session or choose one to reopen |
| **A** | Browse your music in Side A |

Session files relaunch commands. Save your work before closing a window. The SSH picker reads local aliases on demand and connects only after you choose one. Clipboard history requires `cliphist` and an [opt-in watcher](docs/keys.md#clipboard-opt-in).

## Install

Tested on CachyOS with Kitty 0.51.1, Yazi 26.9.1, Fish 4.9.3, mpv 0.42 and FFmpeg 9.1. Other Linux distributions can use equivalent packages. The Kitty session and Yazi plugin interfaces vary by version. Niri and Noctalia are optional.

### 1. Install tools

On an up-to-date Arch or CachyOS system, install the packages for the features you want.

```sh
sudo pacman -S --needed kitty ttf-jetbrains-mono-nerd fish python yazi git less \
  mpv ffmpeg imagemagick poppler resvg chafa 7zip jq fd ripgrep fzf zoxide \
  neovim btop openssh xdg-utils wl-clipboard
```

For the three-pane layout, set up [Codex CLI](https://developers.openai.com/codex/cli/) or replace `codex` with your editor in [the session file](config/kitty/workspace.kitty-session). Nightdesk leaves Codex permissions unchanged.

### 2. Preview and apply

```sh
git clone https://github.com/k-med/Nightdesk.git
cd Nightdesk
./install.py
```

Review the paths before applying. The installer backs up and replaces matching files, including existing Kitty and Yazi settings. It skips unrelated files and refuses to overwrite a destination symlink.

```sh
./install.py --apply
```

Open a fresh Kitty window. The installer copies helpers to `~/.local/bin` and Kitty, Yazi and Fish configuration to `$XDG_CONFIG_HOME` (usually `~/.config`). Fish initializes zoxide if available. Your login shell stays the same. Add `~/.local/bin` to your shell's PATH if needed.

<details>
<summary>Optional desktop defaults</summary>

Preview with `./install.py --desktop` and apply with `./install.py --desktop --apply`.

- Prefer Kitty in `xdg-terminals.list` and the legacy Noctalia launcher setting where present.
- On the stock CachyOS Niri split config, change the Alacritty **Mod+Enter** binding to Kitty and set `TERMINAL` in an existing environment block if unset. **Mod+T** stays unchanged. Log in again to refresh the environment.
- Use installed desktop entries for imv, Okular, LibreOffice, mpv and Nautilus to open images, PDFs, documents, videos and folders. Audio associations stay unchanged. [Review desktop mappings](install.py).

</details>

<details>
<summary>Update or undo</summary>

Run `git pull --ff-only`, preview with `./install.py`, then apply again. The installer copies files, so keep any changes you want to preserve in your fork.

Backups live under `${XDG_STATE_HOME:-~/.local/state}/terminal/backups`. Use the ID printed by the installer and restore the newest change first.

```sh
./install.py --restore BACKUP_ID
./install.py --restore BACKUP_ID --apply
```

Restore stops if it detects later edits. Review them before proceeding. Package installs, media caches and saved sessions are separate.

</details>

## Side A

Nightdesk installs [Side A](https://github.com/k-med/Side-A), a standalone album player for local music. Pick an album artist, press **Tab** to browse records, then **Enter** to play one in disc and track order. Browse the next record while you listen. Press **g** to return to the playing album, **v** to cycle visualizers or **f** to fill the pane with the spectrum.

![Side A showing album artists, artwork, track order and a live audio spectrum](https://raw.githubusercontent.com/k-med/Side-A/v1.2.0/docs/images/albums.png)

Open with **Ctrl+Shift+A** or run `side-a`. A managed installation also provides the original `term-albums` command.

Nightdesk downloads one [pinned release](side-a.lock.json) on first install or upgrade. It checks the SHA-256 digest before writing any files. The dry run stays offline. Existing independent installations stay under their own package manager. Use `./install.py --apply --skip-side-a` to omit the player, or `./install.py --apply --side-a-file /path/to/side-a` with a matching executable for an offline installation.

[Watch the demo](https://github.com/k-med/Side-A/releases/download/v1.2.0/side-a.mp4) · [Controls and library setup](https://github.com/k-med/Side-A/blob/main/docs/music.md) · [Standalone downloads](https://github.com/k-med/Side-A/releases/latest) · [Arch package recipe](https://github.com/k-med/Side-A/tree/main/packaging/aur)

## Screenshots

![Yazi previewing a FLAC file with its cover art and metadata](docs/images/files.png)

In Yazi, press **g s** for Git status, **c p** to copy a path or **g a** to open Side A in the current folder. [See bookmarks and preview formats](docs/yazi.md).

[Shortcut sheet](docs/images/keys.png) · [Split view](docs/images/studio.png) · [Social card and sample post](docs/share.md)

Screenshots use a demo library on an isolated display. The music and artwork were created for the screenshots. No music collection is bundled.

## Get involved

[Contributing and tests](CONTRIBUTING.md) · [Changelog](CHANGELOG.md) · [MIT license](LICENSE)

Nightdesk is an independent project built with [Kitty](https://sw.kovidgoyal.net/kitty/), [Yazi](https://yazi-rs.github.io/), [Fish](https://fishshell.com/), [mpv](https://mpv.io/) and [FFmpeg](https://ffmpeg.org/).
