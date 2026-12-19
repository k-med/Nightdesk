# Albums

Press **Ctrl+Shift+A** in Kitty. Pick an artist with the arrow keys, press **Tab** to browse their albums, then press **Enter** to play a record from the beginning. You can browse another artist while listening. Press **g** to jump back to the playing album.

The player queues one complete album in mpv, in disc and track order, with gapless audio enabled. Playback ends after the last track. Closing the tab ends playback too.

## Choose your collection

The default folder is `~/Music`. If the folder is empty or missing, the player asks for a path. You can also open a specific collection from a shell.

```sh
term-albums "/path/to/My Music"
term-albums --play "/path/to/One Album"
```

To change the default for the shortcut, set the following in your Kitty configuration and open a new window.

```conf
env TERMINAL_MUSIC_DIR=/mnt/media/Music
```

## Controls

| Keys | Action |
| --- | --- |
| ↑ ↓ or `k` `j` | Move through the focused list |
| ← → or `h` `l` | Choose album artist or album |
| Tab | Switch between the two lists |
| `/` | Jump to the first matching artist or album. Enter or Esc leaves search |
| Enter | Start the selected record from track one |
| Space | Pause or resume. When idle, start the selected album |
| `p` / `n` | Previous or next track |
| `[` / `]` | Seek back or forward ten seconds |
| `-` / `+` | Change volume by five percentage points |
| `v` | Cycle through mirrored spectrum, linear layout and hidden bars |
| `g` | Return to the playing album |
| `q` | Stop and exit |

## Tags, artwork and sound

- The browser groups records by **album artist** and **album title**. Artist is the fallback for missing album artist. Give all tracks on a compilation the same album artist, such as “Various Artists”. Editions sharing the same artist and album title appear together.
- Disc and track numbers sort numerically, including values like `2/12`. File paths break ties in natural number order. Untagged files use their folder and filename as the album and song titles.
- The player looks beside the first track for **cover**, **folder**, **front** or **album** in JPG, JPEG, PNG or WebP format, then checks the first track's embedded art. No online cover lookup occurs.
- Use Kitty directly for artwork. A window around 115 columns by 32 rows shows the library, cover, track list and spectrum together. Narrow panes prioritise artwork. Use `--no-art` for a text-only library.
- The spectrum comes from FFmpeg's frequency analysis of the current track. It follows the playback position reported by mpv. On long tracks, seeking far ahead can briefly outrun analysis. The player starts its own mpv process without user scripts or configuration.
- Restart the player to refresh the library. It scans recursively and reuses tags when file size and modification time are unchanged. The local index under `${XDG_CACHE_HOME:-~/.cache}/term-albums/` contains absolute paths and tags. Each root has its own cache. Delete the corresponding index to force a full rescan.

## Standalone use

Run `bin/term-albums` from this checkout with Python 3.10+ including curses, FFmpeg with ffprobe and the showfreqs filter, and mpv with JSON IPC support. No pip packages are required. Use a UTF-8 terminal with 256 colours. The browser supports AAC, AIFF, ALAC, APE, FLAC, M4A, MP3, Ogg, Opus, WAV, WMA and WavPack files that the local decoders can read.

For a silent preview use `term-albums --play --silent DIRECTORY`. For a machine-readable index use `term-albums --list DIRECTORY`. Review that JSON before sharing it because it includes local paths. The tests generate temporary audio and use mpv's null output, so they never need your personal collection or speakers.
