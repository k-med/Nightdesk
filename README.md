# Terminal

A Kitty workspace for code, files and full albums. Built on CachyOS with Niri and Fish, in charcoal, sage and lavender.

[Install](#install) · [Shortcut guide](docs/keys.md) · [Album player](docs/music.md) · [Yazi previews](docs/yazi.md) · [Screenshots](#screenshots) · [MIT](LICENSE)

![Albums playing Saltwater, with a local cover, album artist browser, track order and mirrored spectrum](docs/images/albums.png)

## Play a whole record

Pick an album artist, press **Tab** to browse their albums, then **Enter** to play from track one. The player queues the full album in disc and track order, enables gapless playback in mpv and stops at the end. Browse another record without interrupting playback. Press **g** to return to the one playing.

The player reads local tags and artwork. The spectrum follows the audio through FFmpeg. Press **v** to change the view, **/** to find an artist or album and **q** to quit. [Player controls and library setup](docs/music.md)

Try it on its own in Kitty with Python 3.10+, FFmpeg and mpv installed. This leaves your existing terminal configuration alone.

```sh
git clone https://github.com/k-med/terminal.git
cd terminal
./bin/term-albums "$HOME/Music"
```

## The workspace

Press **Ctrl+Shift+Space** for a searchable shortcut sheet in the current pane. The bottom bar shows the shortcuts that fit alongside your tabs.

| Hold Ctrl+Shift | Action |
| --- | --- |
| **A** | Browse and play albums |
| **G** / **F4** | Start Codex or resume a conversation |
| **L** / **Alt+L** | Open Codex, Yazi and Fish here or choose a project |
| **Y** | Browse files in a split with inline previews |
| **F** / **O** | Find and open a file or open the folder on the desktop |
| **Enter** / **D** | Split side by side or top and bottom |
| **Arrows** / **Z** | Focus a pane or zoom and restore it |
| **S** / **Alt+S** | Save or load a Kitty session |

[All bindings](docs/keys.md) include Neovim, btop, SSH aliases, history search and an optional Wayland clipboard picker. Session files relaunch commands. They cannot restore unsaved edits or live processes.

![Kitty split with the shortcut sheet on the left and Yazi previewing a FLAC file on the right](docs/images/studio.png)

## Install

Tested on **CachyOS Linux** with Kitty 0.51.1, Yazi 26.9.1, Fish 4.9.3, mpv 0.42 and FFmpeg 9.1. The Kitty session commands and Yazi Lua interfaces are version sensitive. Other Linux systems can use equivalent packages. Niri and Noctalia are optional.

### 1. Choose dependencies

For an up-to-date Arch or CachyOS system, the following packages cover the terminal, player, previews and launchers.

```sh
sudo pacman -S --needed kitty ttf-jetbrains-mono-nerd fish python yazi git less \
  mpv ffmpeg imagemagick poppler resvg chafa 7zip jq fd ripgrep fzf zoxide \
  neovim btop openssh xdg-utils wl-clipboard
```

Optional desktop apps include `imv`, `okular`, `libreoffice-fresh`, `nautilus` and `cliphist`. Clipboard history requires a separate watcher and stays opt-in. For the three-pane coding workspace, install and sign in to the [Codex CLI](https://developers.openai.com/codex/cli/) or substitute your editor for `codex` in [workspace.kitty-session](config/kitty/workspace.kitty-session). Codex permissions are unchanged.

### 2. Preview and apply

Run from the checkout as your normal user. Review the listed paths first. The installer copies the profile over same-named files, including Kitty and Yazi settings. It backs up previous versions and leaves unrelated files alone. It refuses to replace a symlink at a file destination.

```sh
./install.py
./install.py --apply
```

Open a fresh Kitty window and press **Ctrl+Shift+Space**. The installer places helpers in `~/.local/bin` and installs Kitty, Yazi and a small Fish startup file under `$XDG_CONFIG_HOME` (normally `~/.config`). It leaves your login shell unchanged. Fish initializes zoxide when installed. Other shells should include `~/.local/bin` on PATH.

### 3. Optional desktop defaults

Use this additional step only if you want desktop file associations and terminal preferences changed.

```sh
./install.py --desktop
./install.py --desktop --apply
```

- Prefers `kitty.desktop` in `xdg-terminals.list` and updates the legacy Noctalia launcher setting when present.
- In the stock CachyOS Niri split config, switches the Alacritty **Mod+Enter** binding to Kitty and adds `TERMINAL "kitty"` to an existing environment block if unset. **Mod+T** is left alone. Other layouts can add `Mod+Return { spawn "kitty"; }` to their Niri binds block. Existing applications may need a new login to inherit the environment.
- Updates supported MIME types for installed desktop entries only. Images open with imv, PDFs with Okular, documents with LibreOffice, videos with mpv and folders with Nautilus. Audio defaults remain yours. [See the exact file list and desktop mappings](install.py).

### Update or undo

Pull changes with `git pull --ff-only`, review `./install.py`, then apply again. Copies are independent of the checkout. Keep customizations in your fork if you want them included on every update.

Each change prints its backup ID. Snapshots live under `${XDG_STATE_HOME:-~/.local/state}/terminal/backups`. Restore the most recent change first. The installer stops if a destination has been edited since installation. Review those edits before proceeding.

```sh
./install.py --restore BACKUP_ID
./install.py --restore BACKUP_ID --apply
```

Restore reverses managed file changes. Package installs, media caches and sessions are separate.

## Screenshots

![Yazi displaying audio tags and an original sunset cover from a local album](docs/images/files.png)

**Yazi** displays embedded or nearby cover art, Office text, PDF pages, images and video frames. Press **g a** to launch Albums in the current folder, **g s** for Git status and **c p** to copy a path. [Preview formats, limits and bookmarks](docs/yazi.md)

[Full-size player](docs/images/albums.png) · [Quick keys](docs/images/keys.png) · [Split view](docs/images/studio.png) · [Social card and sample post](docs/share.md)

Captured from running Kitty windows on an isolated display with a larger font and an opaque background. The demo artists, generated audio and cover art were made for these screenshots. No music collection is bundled.

## Troubleshooting

- **A shortcut closes immediately** — run its command directly in a shell to see the dependency error. Check `command -v term-albums` and `command -v codex`.
- **Missing cover or track list** — try a full-width Kitty window outside tmux. The player shows fewer columns when space is limited. See [artwork lookup](docs/music.md#tags-artwork-and-sound).
- **Slow first launch** — the player scans your library once and caches file metadata locally. Subsequent launches reuse tags for unchanged files.
- **Office formatting** — the inline preview extracts text and stored values. Open the file in a desktop editor to see page layout, charts and formulas.

## Development

See [contributing and test instructions](CONTRIBUTING.md) and the [changelog](CHANGELOG.md). This is an independent configuration and set of tools built around [Kitty](https://sw.kovidgoyal.net/kitty/), [Yazi](https://yazi-rs.github.io/), [mpv](https://mpv.io/), [FFmpeg](https://ffmpeg.org/) and [Fish](https://fishshell.com/). The original code and documentation are released under the [MIT License](LICENSE).
