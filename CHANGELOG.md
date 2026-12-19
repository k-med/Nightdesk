# Changelog

## 1.2.0 · 2026-12-19

- [Side A](https://github.com/k-med/Side-A) now owns player development, tests, documentation and packaging.
- Nightdesk installs its verified release on demand. Independent player installations are preserved.
- Added optional offline and skip modes. The Kitty and Yazi launchers use `side-a`.
- Existing Nightdesk installations keep `term-albums` and the same library cache.

## 1.1.0 · 2026-12-19

Terminal is now **Nightdesk**, a Linux workspace built around Kitty, Yazi and Fish. The repository URL and existing commands still work.

- Open projects and sessions, browse files and launch tools from the searchable shortcut guide.
- Launch **Side A** with `side-a`, `term-albums` or **Ctrl+Shift+A** in Nightdesk.
- Press **v** to cycle Prism, Drift, Pulse and off. Press **f** while playing for the expanded view.
- Build the standalone player using the [Arch recipe](https://github.com/k-med/Nightdesk/tree/v1.1.0/packaging/aur). It includes no workspace settings. This is a review build and has not been submitted to the AUR.
- The SSH picker reads local aliases on demand. The [privacy notes](https://github.com/k-med/Nightdesk/blob/v1.1.0/docs/keys.md#ssh-privacy) describe what stays on your machine.

To upgrade an existing checkout, run `git pull --ff-only`, review `./install.py` and run `./install.py --apply`. Open a fresh Kitty window.

## 1.0.0 · 2026-12-19

- Added a charcoal and sage Kitty profile with adaptive hints, a searchable shortcut guide and project sessions.
- Added album artist navigation, whole-record queues, local artwork, search and audio-reactive spectra.
- Added matching Yazi previews for Office documents and music with Git, clipboard and folder shortcuts.
- Added a Fish integration for zoxide and optional desktop defaults.
- Added a per-user installer with preview, snapshots, validation and restore.
