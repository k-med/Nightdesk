# Nightdesk shortcuts

Press **Ctrl+Shift+Space** for a searchable guide inside the active pane. Use
`/` to search, `n` for the next match, and `q` to return. The guide adapts to the
pane width. The bottom bar keeps the most common shortcuts visible until tabs
need the space.

## Launch tools

Hold **Ctrl+Shift** and press the key in the left column. An additional
`Alt` in the table means to hold all three modifiers.

| Key | Action |
| --- | --- |
| Space | Show shortcut guide |
| A | Open [Side A](music.md) in a tab |
| G / F4 | Start Codex / pick a conversation to resume in this directory |
| L / Alt+L | Open a workspace here / pick a project first |
| Y | Split off [Yazi](yazi.md) beside the current pane |
| F / O | Find a file to open / open this folder in the desktop file manager |
| M / B | Open Neovim / btop |
| K | Select a saved host and connect with OpenSSH |
| X | Pick a clipboard entry and copy it back to the Wayland clipboard |
| F3 | Search Kitty commands |

The file finder respects fd's ignore rules. It hands the selected file to
`xdg-open`, so your desktop decides which app opens it.

### SSH privacy

Nightdesk reads literal `Host` aliases from `~/.ssh/config` each time you open
the picker. The list stays local and the picker saves no copy. Press Esc to
leave or select an alias to start OpenSSH. The picker skips wildcards and
`Include` files. Use `ssh hostname` for other hosts. Close the menu before
sharing your screen if hostnames are private.

### Workspaces

From a terminal run `term-workspace` or `term-workspace "/path/to/project"`.
This opens a fresh window with Codex on the left, Yazi at top right and Fish
below. The [session file](../config/kitty/workspace.kitty-session) controls the
layout and launch commands. Select a wide window to keep all three panes
readable. Use **Ctrl+Shift+Z** to zoom and restore the focused pane.

The project picker looks two directory levels below `~/Projects`, falling back
to your home directory. Set a custom root in `kitty.conf` with
`env TERMINAL_PROJECTS=${HOME}/src`. Reload with **Ctrl+Shift+F5**.

### Clipboard opt-in

The clipboard picker uses `cliphist`, `fzf` and `wl-copy`. It requires an existing
history watcher. In Noctalia, enable clipboard history if you want new copies
recorded. Clipboard history can persist sensitive text and images on disk.
Selecting an entry copies it. Paste it yourself with **Ctrl+Shift+V**.

## Panes, tabs and sessions

Hold **Ctrl+Shift** unless the complete combination is given.

| Key | Action |
| --- | --- |
| Enter / D | Split side by side / top and bottom |
| Arrows / [ / ] | Focus a neighbor / cycle panes |
| Alt+Left / Alt+Right | Move the pane backward / forward |
| R / Z | Resize / zoom |
| W / Q | Close pane / close tab |
| N / T | Open window / tab |
| Alt+T | Rename tab |
| Comma / period | Move tab backward / forward |
| S / Alt+S | Save a session / choose a saved session |
| **Ctrl+Tab** / **Ctrl+Shift+Tab** | Next / previous tab |

To save the layout, enter a simple name such as `studio` and review the file
that Kitty opens. By default these files live in
`~/.local/state/terminal/sessions/`. Save a session before trying the chooser.
Kitty starts new processes from the saved commands. It does not preserve
in-memory work or running jobs. Use Codex resume for chat history and a
terminal multiplexer for long-running jobs. Review session files before using
them and keep private paths or arguments out of shared configurations.

## Text and appearance

Hold **Ctrl+Shift** for each shortcut. For a sequence such as `P then F`,
release the modifiers after pressing `P`.

| Key | Action |
| --- | --- |
| C / V | Copy / paste |
| / or H | Search scrollback / view history |
| PageUp / PageDown | Scroll by a page |
| Home / End | Jump to top / bottom |
| I | View last shell command output with shell integration |
| E / U | Open a link / pick a Unicode character |
| P then F / P then L | Insert a displayed path / line |
| + / - / Backspace | Increase / decrease / reset font size |
| Alt+Up / Alt+Down | Increase / decrease opacity |
| F10 / F11 | Toggle maximized / fullscreen |
| F1 / F2 / F5 / F6 | Kitty manual / edit / reload / inspect settings |

## Troubleshooting

If a shortcut closes immediately, run its command from Fish or another shell.
Try `command -v codex`, `command -v term-workspace` or `command -v side-a` to
check the executable path. If you changed the profile, open a new Kitty window.
Use **Ctrl+Shift+F6** to inspect the active Kitty settings.

## Dependencies and customization

The mappings target Kitty 0.51, Python 3.10+, Bash, less, fd, fzf, xdg-utils,
OpenSSH, Neovim, btop, Fish, Yazi and the Codex CLI. Install only the tools you
plan to use. The clipboard picker needs Wayland and the optional packages above.
Kitty looks in `~/.local/bin` for the helper scripts. The workspace uses the
normal Codex permissions and sign-in flow.

Edit [kitty.conf](../config/kitty/kitty.conf) for mappings,
[keys.txt](../config/kitty/keys.txt) for guide text and
[tab_bar.py](../config/kitty/tab_bar.py) for hints. In the guide, each key takes
the first 14 character positions, followed by its label. Run
`term-action keys --print` to check the result.
