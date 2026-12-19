#!/bin/sh
# Local checks. No package installations, network access or desktop changes.
set -eu
cd "$(dirname "$0")"
if command -v shellcheck >/dev/null; then
    shellcheck bin/term-workspace
else
    bash -n bin/term-workspace
fi
if command -v fish >/dev/null; then
    fish -n config/fish/conf.d/terminal.fish
else
    echo "Fish missing, skipping Fish syntax check"
fi
python3 - <<'PY'
from pathlib import Path
try:
    import tomllib
except ImportError:
    print("TOML syntax check needs Python 3.11+")
else:
    for p in Path("config").rglob("*.toml"):
        tomllib.loads(p.read_text())
PY
python3 -m unittest discover -s tests -v
