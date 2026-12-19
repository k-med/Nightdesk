#!/usr/bin/env python3
"""Install the Nightdesk profile for one user, with a reversible change plan."""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tempfile
import urllib.request
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
HOME = Path.home()
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
STATE = Path(os.getenv("XDG_STATE_HOME") or HOME / ".local/state") / "terminal"
BACKUPS = STATE / "backups"
LOCAL_BIN = HOME / ".local/bin"
LEGACY_PLAYER = "0bb91420e2762247750137e610cd94b16187b56c157a322edd0037103e754dc1"
PENDING_DOWNLOAD = object()
APPS = [Path(os.getenv("XDG_DATA_HOME") or HOME / ".local/share") / "applications"]
APPS += [Path(p) / "applications" for p in os.getenv("XDG_DATA_DIRS", "/usr/local/share:/usr/share").split(":") if p]
MIME = {
    "imv.desktop": "image/png image/jpeg image/webp image/gif image/svg+xml image/avif",
    "org.kde.okular.desktop": "application/pdf",
    "libreoffice-writer.desktop": "application/vnd.openxmlformats-officedocument.wordprocessingml.document application/msword application/vnd.oasis.opendocument.text",
    "libreoffice-calc.desktop": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet application/vnd.ms-excel application/vnd.oasis.opendocument.spreadsheet",
    "libreoffice-impress.desktop": "application/vnd.openxmlformats-officedocument.presentationml.presentation application/vnd.ms-powerpoint application/vnd.oasis.opendocument.presentation",
    "mpv.desktop": "video/mp4 video/x-matroska video/webm",
    "org.gnome.Nautilus.desktop": "inode/directory",
}


def contents(path):
    if path.is_symlink():
        raise ValueError(f"Refusing to replace a symlink: {path}")
    return path.read_bytes() if path.exists() else None


def write(path, data, mode):
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        f.write(data)
    try:
        os.chmod(f.name, mode)
        os.replace(f.name, path)
    finally:
        Path(f.name).unlink(missing_ok=True)


def mime_config(text):
    """Preserve comments, unrelated associations and the added-applications section."""
    lines = text.splitlines()
    if "[Default Applications]" not in lines:
        lines = ["[Default Applications]", ""] + lines
    start = lines.index("[Default Applications]") + 1
    end = next((i for i in range(start, len(lines)) if lines[i].startswith("[")), len(lines))
    overrides = {}
    for app, types in MIME.items():
        if any((base / app).is_file() for base in APPS):
            overrides.update(dict.fromkeys(types.split(), app))
        else:
            print(f"Skip missing desktop entry {app}")
    unchanged = [line for line in lines[start:end] if line.partition("=")[0].strip() not in overrides]
    lines[start:end] = [f"{mime}={app}" for mime, app in overrides.items()] + unchanged
    return "\n".join(lines) + "\n"


def desktop():
    terminals = CONFIG / "xdg-terminals.list"
    lines = (contents(terminals) or b"").decode().splitlines()
    yield terminals, "kitty.desktop\n" + "".join(line+"\n" for line in lines if line != "kitty.desktop")
    mime = CONFIG / "mimeapps.list"
    yield mime, mime_config((contents(mime) or b"").decode())
    legacy = CONFIG / "noctalia/settings.json"
    if legacy.exists():
        text = contents(legacy).decode()
        if "terminalCommand" in json.loads(text).get("appLauncher", {}):
            yield legacy, re.sub(r'("terminalCommand"\s*:\s*)"[^"]*"', r'\1"kitty -e"', text, count=1)
    # Update only the stock CachyOS split configuration. Other layouts are manual.
    niri = CONFIG / "niri/cfg"
    binding = niri / "keybinds.kdl"
    if binding.exists():
        text = contents(binding).decode()
        yield binding, re.sub(r'(?m)^([ \t]*Mod\+Return\s+[^\n]*spawn "alacritty";[^\n]*)$',
                              lambda m: m[0].replace("Alacritty", "Kitty").replace('"alacritty"', '"kitty"'), text)
    misc = niri / "misc.kdl"
    if misc.exists():
        text = contents(misc).decode()
        if not re.search(r'(?m)^\s*TERMINAL\s+', text):
            text = re.sub(r'(?m)^([ \t]*)environment \{[ \t]*$', r'\g<0>\n\1    TERMINAL "kitty"', text, count=1)
        yield misc, text


def side_a(args):
    """Keep package-managed commands intact. Only upgrade known Nightdesk copies."""
    if args.skip_side_a:
        return {}
    player, launcher = LOCAL_BIN / "term-albums", LOCAL_BIN / "side-a"
    wrapper = (ROOT / "bin/side-a").read_bytes()
    marker = STATE / "side-a.sha256"
    previous = (contents(marker) or b"").strip()
    managed = (
        not launcher.is_symlink() and not player.is_symlink()
        and contents(launcher) == wrapper and player.is_file()
        and digest(contents(player)).encode() in (LEGACY_PLAYER.encode(), previous)
    )
    if not managed and any(
        path.is_symlink() or path.exists() or shutil.which(path.name)
        for path in (player, launcher)
    ):
        if args.side_a_file:
            raise ValueError("External Side A commands found. Omit --side-a-file to keep them.")
        print("Keeping existing Side A commands. Manage updates with their original installer.")
        return {}

    lock = json.loads((ROOT / "side-a.lock.json").read_text())
    version, expected = lock.get("version"), lock.get("sha256")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", str(version)) or not re.fullmatch(r"[a-f0-9]{64}", str(expected)):
        raise ValueError("Invalid Side A release lock")
    url = f"https://raw.githubusercontent.com/k-med/Side-A/v{version}/src/side_a.py"
    if args.side_a_file:
        data = args.side_a_file.read_bytes()
    elif managed and digest(contents(player)) == expected:
        data = contents(player)
    elif not args.apply:
        print(f"Would download Side A {version} from {url} and verify SHA-256")
        data = PENDING_DOWNLOAD
    else:
        print(f"Downloading Side A {version} from {url}")
        try:
            with urllib.request.urlopen(url, timeout=30) as response:
                data = response.read(2 * 1024 * 1024)
        except (OSError, http.client.HTTPException) as exc:
            raise ValueError("Could not download Side A. Retry with --side-a-file PATH "
                             f"or --skip-side-a. {exc}") from exc
    if data is not PENDING_DOWNLOAD and digest(data) != expected:
        raise ValueError(f"Side A {version} failed SHA-256 verification. No changes written.")
    return {
        player: (data, 0o755),
        launcher: (wrapper, 0o755),
        marker: ((expected + "\n").encode(), 0o600),
    }


def plan(args):
    items = {}
    for source, target in [(ROOT / "bin", LOCAL_BIN), (ROOT / "config", CONFIG)]:
        for p in sorted(source.rglob("*")):
            if not p.is_file() or "__pycache__" in p.parts or p.name.startswith("."):
                continue
            if p.parent == ROOT / "bin" and p.name in ("side-a", "term-albums"):
                continue
            if p.suffix not in (".lua", ".toml", ".py", ".conf", ".txt", ".kitty-session", ".fish") and p.parent != ROOT / "bin":
                continue
            items[target / p.relative_to(source)] = (p.read_bytes(), 0o755 if source.name == "bin" else 0o644)
    if args.desktop:
        for dest, text in desktop():
            items[dest] = (text.encode(), stat.S_IMODE(dest.stat().st_mode) if dest.exists() else 0o600)
    items.update(side_a(args))
    return items


def digest(data):
    return hashlib.sha256(data).hexdigest() if data is not None else None


def restore_plan(name):
    if not re.fullmatch(r"[0-9TZ-]+", name):
        raise ValueError("Pass a backup ID printed by this installer")
    base = BACKUPS / name
    changes = {}
    for row in json.loads((base / "manifest.json").read_text()):
        path = Path(row["path"])
        previous = (base / row["file"]).read_bytes() if row["file"] else None
        now = contents(path)
        if digest(now) != row["installed"] and now != previous:
            raise ValueError(f"Edited since install: {path}. Reconcile with {base} before restoring.")
        changes[path] = (previous, row["mode"])
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Write changes (default is a dry run)")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--desktop", action="store_true", help="Also update supported desktop and file defaults")
    group.add_argument("--restore", metavar="ID", help="Reverse a named installation or restore")
    music = parser.add_mutually_exclusive_group()
    music.add_argument("--skip-side-a", action="store_true", help="Leave Side A commands unchanged")
    music.add_argument("--side-a-file", type=Path, metavar="PATH",
                       help="Use an offline copy of side_a.py matching side-a.lock.json")
    args = parser.parse_args()
    if args.restore and (args.skip_side_a or args.side_a_file):
        parser.error("Side A options only apply to installations")
    items = restore_plan(args.restore) if args.restore else plan(args)
    changes = {}
    for path, (data, mode) in items.items():
        old = contents(path)
        old_mode = stat.S_IMODE(path.stat().st_mode) if old is not None else None
        if old == data and old_mode == mode:
            continue
        print("remove" if data is None else "create" if old is None else "update", path)
        changes[path] = (old, old_mode)
    if not changes:
        print("Up to date.")
        return
    if not args.apply:
        print("Dry run. Add --apply to write these files.")
        return
    backup = BACKUPS / datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S-%fZ")
    backup.mkdir(mode=0o700, parents=True)
    rows = []
    for i, (path, (old, mode)) in enumerate(changes.items()):
        filename = str(i) if old is not None else None
        if filename:
            (backup / filename).write_bytes(old)
        rows.append(dict(path=str(path), file=filename, mode=mode, installed=digest(items[path][0])))
    (backup / "manifest.json").write_text(json.dumps(rows, indent=2))
    print(f"Backup: {backup}\nUndo: ./install.py --restore {backup.name} --apply")
    applied = []
    try:
        for path in changes:
            write(path, *items[path])
            applied.append(path)
        if any(CONFIG / "niri" in path.parents for path in changes) and shutil.which("niri"):
            subprocess.run(["niri", "validate"], check=True)
    except BaseException:
        for path in reversed(applied):
            write(path, *changes[path])
        raise
    print("Open a fresh Kitty window.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        raise SystemExit(f"Installer stopped: {e}")
