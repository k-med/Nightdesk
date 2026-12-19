# Files and previews in Nightdesk

Press **Ctrl+Shift+Y** in Nightdesk to open Yazi beside your work. Use **Ctrl+Shift+Z** to give the preview more space. To try the configuration from a checkout without installing it, run the following in Bash from the repository root.

```bash
PATH="$PWD/bin:$PATH" YAZI_CONFIG_HOME="$PWD/config/yazi" yazi
```

The theme uses charcoal, lavender and sage. The header shortens its hints on narrow terminals. In Git working trees it reads the symbolic branch when you change directories. A detached HEAD has no branch label.

## Everyday keys

Press the keys in each sequence one at a time. Lowercase and uppercase letters do different things.

| Keys | Action |
| --- | --- |
| `j` / `k`, `h` / `l` | Move down or up, leave or enter a directory |
| `J` / `K` | Scroll a document, change PDF page or step through a video preview |
| `Enter` / `O` | Open with the default app or choose an action |
| `g a` | Open [Side A](music.md) in the current directory. Use this inside a music folder to keep scanning fast. |
| `g s` | Show Git branch and short status. Press `q` to return. |
| `g h`, `g d`, `g c` | Home, Downloads, config |
| `g m`, `g p`, `g v` | Music, Pictures, Videos |
| `g w`, `g r` | Documents, Projects |
| `c p` / `c c` | Copy the full file path to paste into an editor or Codex |
| `s` / `S` | Search filenames or file contents |
| `z` / `Z` | Fuzzy-find files or jump to a directory from zoxide history |
| `~` / `q` | Show all bindings or quit |

Bookmarks assume conventional English folder names. Edit [keymap.toml](../config/yazi/keymap.toml) if your directories differ.

## Preview behavior

- **Images, video, PDF and archives** use Yazi's built-in previews. Video steps use nearby keyframes so short clips may show the same frame repeatedly. Hover over an archive to list its contents. Enter can extract the archive.
- **Audio** shows available tags, codec, sample rate, duration and track number. The preview looks for embedded artwork, then `cover.jpg`, `cover.png`, `folder.jpg`, `front.jpg` or `Cover.jpg` alongside the track. A short pane may only fit text. On audio files, `O` also offers Side A.
- **Office** previews extract local text from DOCX, PPTX, XLSX, ODT, ODP and ODS. They skip macros, external references and formula evaluation. Spreadsheets show stored values. Formatting, blank columns and display order may differ from the editor. For layout, legacy formats or encrypted files use the desktop application. The helper limits archive size, XML size and text output to keep browsing responsive.

## Requirements and checks

Tested with Yazi 26.9.1 on Linux. The Lua plugins use its current preview and header interfaces. Older releases may need different configuration. Yazi must be able to find `term-preview` and `term-albums` on `PATH`. No plugin manager or Python packages are needed.

| Feature | Programs |
| --- | --- |
| Office and audio | Python 3, FFmpeg including ffprobe |
| Images, SVG, PDF, video, archives | ImageMagick, resvg, Poppler, FFmpeg, 7-Zip |
| Navigation and search | fd, ripgrep, fzf, zoxide |
| Clipboard and Git | wl-clipboard on Wayland, Git, less |

Use `ya env` to inspect Yazi's active configuration. To diagnose a preview, run `term-preview audio "/path/to/track.flac"` or `term-preview office "/path/to/file.docx"`. Run the helper tests with `python3 -B -m unittest discover -s tests -p 'test_preview*'` from the repository root.
