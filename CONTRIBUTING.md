# Contributing

Please keep changes small enough to test independently. For UI changes include the terminal size, the Kitty and Yazi versions, and a screenshot with synthetic data. A narrow split and a full window should both remain usable.

## Run locally

Use Linux, Python 3.10 or newer, FFmpeg, mpv and Kitty 0.51. Run from the repository root.

```sh
./check.sh
```

The tests create disposable homes, generate audio and documents, and run mpv with a silent output device. The mpv test needs local socket pairs. The Kitty parser test skips when a recent Kitty is unavailable. The check script validates shell syntax and TOML as well. Exercise the actual Kitty and Yazi UI locally as well.

## Manual checks

- Open a new Kitty window. Resize a split and check that the hint bar leaves room for tab titles.
- Press Ctrl+Shift+Space. Search for a shortcut, close the guide and confirm focus returns.
- Test an album with disc and track numbers, a compilation, a file with no art, a seek and a track transition.
- Browse an image, a PDF, an Office document and an audio file in Yazi, then try the Git status pager.

## Reporting issues

Include reproduction steps, expected and actual behavior, distribution, display server and program versions. Redact user names, absolute paths, host aliases and metadata. Never attach a real music index, session dump, clipboard history, account settings or credentials. For sensitive reports use GitHub private vulnerability reporting if available or contact the maintainer privately.
