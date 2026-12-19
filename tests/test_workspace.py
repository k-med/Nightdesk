import json
import os
from pathlib import Path
import re
import runpy
import shutil
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
ENV = dict(os.environ, KITTY_CONFIG_DIRECTORY=str(ROOT / "config/kitty"))


class WorkspaceTests(unittest.TestCase):
    def test_session_uses_literal_directory(self):
        # Capture arguments instead of launching a graphical window.
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp) / "album $name 'Dawn'"
            directory.mkdir()
            stub = Path(tmp) / "kitty"
            stub.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
            stub.chmod(0o755)
            env = dict(ENV, PATH=tmp + os.pathsep + ENV["PATH"])
            cmd = [ROOT / "bin/term-workspace", directory]
            argv = subprocess.check_output(cmd, env=env, text=True).splitlines()
            self.assertEqual(argv[:4], ["--detach", "--directory", str(directory), "--session"])
            self.assertEqual(Path(argv[4]), ROOT / "config/kitty/workspace.kitty-session")

    def test_sheet_wrap(self):
        for width in (40, 80, 110):
            env = dict(ENV, COLUMNS=str(width))
            cmd = [ROOT / "bin/term-action", "keys", "--print"]
            text = subprocess.check_output(cmd, env=env, text=True)
            text = re.sub(r"\033\[[0-9;]*m", "", text)
            self.assertIn("Albums", text)
            self.assertIn("Choose project", text)
            self.assertLessEqual(max(map(len, text.splitlines())), width)

    def test_literal_aliases(self):
        aliases = runpy.run_path(str(ROOT / "bin/term-action"))["aliases"]
        self.assertEqual(aliases("Host * !test box # none\nhost=Lab box\n  HostName x\nHost -V *.test\n"),
                         ["box", "Lab"])

    @unittest.skipUnless(shutil.which("kitty"), "needs Kitty")
    def test_real_kitty_parser(self):
        version = subprocess.check_output(["kitty", "--version"], text=True)
        if tuple(map(int, version.split()[1].split(".")[:2])) < (0, 51):
            self.skipTest("Kitty 0.51+ parser required")
        script = """
import json
from pathlib import Path
from types import SimpleNamespace
from kitty.config import load_config
from kitty.keys import Mappings
from kitty.launch import parse_launch_args
from kitty.session import parse_session
from kitty.tab_bar import load_custom_draw_tab_module

errors = []
options = load_config('config/kitty/kitty.conf', accumulate_bad_lines=errors)
bindings = {}
mock = SimpleNamespace(get_active_window=lambda: None)
for trigger, candidates in options.keyboard_modes[''].keymap.items():
    if trigger.mods == 5 and trigger.key in (97, 112):
        active = Mappings.matching_key_actions(mock, candidates)
        bindings[chr(trigger.key)] = [c.definition for c in active]
    if candidates[-1].definition_location.file.endswith('kitty.conf'):
        for action in options.alias_map.resolve_aliases(candidates[-1].definition):
            if action.func == 'launch':
                parse_launch_args(list(action.args))
session = next(parse_session(Path('config/kitty/workspace.kitty-session').read_text(), options))
tab = session.tabs[0]
draw = load_custom_draw_tab_module()['draw_tab']
print(json.dumps([str(errors), bindings, tab.active_window_idx, callable(draw),
                  [[s.launch_spec.args[0], s.launch_spec.opts.location] for s in tab.windows]]))
"""
        cmd = ["kitty", "+runpy", script]
        info = json.loads(subprocess.check_output(cmd, env=ENV, cwd=ROOT, text=True))
        errors, keys, focus, bar, windows = info
        self.assertEqual(errors, "[]")
        self.assertEqual(len(keys["a"]), 1)
        self.assertIn("term-albums", keys["a"][0])
        self.assertTrue(any("--type path" in x for x in keys["p"]))
        self.assertEqual(focus, 0)
        self.assertTrue(bar)
        self.assertEqual(windows, [["codex", "default"], ["yazi", "vsplit"], ["fish", "hsplit"]])


if __name__ == "__main__":
    unittest.main()
