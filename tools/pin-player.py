#!/usr/bin/env python3
"""Update only Nightdesk's Side A release reference, never copy player code."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

if len(sys.argv) != 2:
    raise SystemExit("Usage: python3 tools/pin-player.py /path/to/Side-A")
root = Path(sys.argv[1]).resolve()


def git(*args):
    return subprocess.check_output(["git", "-C", str(root), *args])


if git("status", "--porcelain").strip():
    raise SystemExit("Commit or set aside changes to Side A before pinning.")
tag = git("describe", "--tags", "--exact-match", "--match", "v[0-9]*").decode().strip()
if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
    raise SystemExit("Expected a stable release tag such as v1.2.0")
data = git("show", tag + ":src/side_a.py")
pin = {"version": tag[1:], "sha256": hashlib.sha256(data).hexdigest()}
lock = Path(__file__).resolve().parents[1] / "side-a.lock.json"
lock.write_text(json.dumps(pin, indent=2) + "\n")
print(f"{tag}  {pin['sha256']}  side-a")
