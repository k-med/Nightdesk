# Contributing to Nightdesk

Please keep changes small enough to test independently. For UI changes include the terminal size, the Kitty and Yazi versions, and a screenshot with synthetic data. A narrow split and a full window should both remain usable.

## Run locally

Use Linux, Python 3.10 or newer, FFmpeg, mpv and Kitty 0.51. Python 3.11+ enables the TOML syntax check. Run from the repository root.

```sh
./check.sh
```

The tests create disposable homes, generate audio and documents, and check the Side A installer against synthetic files. The Kitty parser test skips when a recent Kitty is unavailable. The check script validates shell syntax and checks TOML when supported. Exercise the affected shortcuts in Kitty and Yazi before opening a pull request.

## Manual checks

- Open a new Kitty window. Resize a split and check that the hint bar leaves room for tab titles.
- Press Ctrl+Shift+Space. Search for a shortcut, close the guide and confirm focus returns.
- Choose a test project with spaces in its path. Check each pane starts in that folder, then save and reopen a session.
- In Side A, try a multidisc album, a compilation and a track without art. Seek and let one song play through to the next.
- Browse an image, a PDF, an Office document and an audio file in Yazi, then try the Git status pager.

## Side A integration

Develop, test and package the player in [Side A](https://github.com/k-med/Side-A). Nightdesk only maintains the integration and [version pin](side-a.lock.json). For a new release, use `python3 tools/pin-player.py /path/to/Side-A` with a clean tagged checkout. Check the digest against the published SHA256SUMS, review the lock diff, run `./check.sh` and test `./install.py --side-a-file /path/to/Side-A/src/side_a.py` before applying.

## Reporting issues

Include reproduction steps, expected and actual behavior, distribution, display server and program versions. Redact user names, absolute paths, host aliases and metadata. Never attach a real music index, session dump, clipboard history, account settings or credentials. For sensitive reports use GitHub private vulnerability reporting if available or contact the maintainer privately.
