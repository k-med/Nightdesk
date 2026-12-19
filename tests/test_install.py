from pathlib import Path
import hashlib
import io
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "install.py"


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.config = self.home / ".config"
        self.local_bin = self.home / ".local/bin"
        # Keep tests independent of the real user's packages and network.
        self.env = dict(HOME=tmp.name, PATH=str(self.local_bin), https_proxy="http://127.0.0.1:1")
        fixture = self.home / "checkout"
        fixture.mkdir()
        self.script = fixture / "install.py"
        shutil.copy(SCRIPT, self.script)
        for name in ("bin", "config"):
            (fixture / name).symlink_to(SCRIPT.parent / name, target_is_directory=True)
        self.local_file = self.home / "side_a.py"
        self.lock = fixture / "side-a.lock.json"
        self.pin(b"#!/usr/bin/env python3\nprint('first')\n")
        self.profile = self.config / "kitty/kitty.conf"
        self.profile.parent.mkdir(parents=True)
        self.profile.write_text("# local\n")
        self.profile.chmod(0o600)

    def run_cli(self, *args, ok=True):
        p = subprocess.run([sys.executable, self.script, *args], env=self.env, text=True, capture_output=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout if ok else p.stderr

    def pin(self, payload):
        self.local_file.write_bytes(payload)
        self.lock.write_text(json.dumps({"version": "1.2.0", "sha256": hashlib.sha256(payload).hexdigest()}))

    def backup(self):
        return next((self.home / ".local/state/terminal/backups").iterdir()).name

    def test_default_dry_run_idempotent_restore(self):
        result = self.run_cli()
        self.assertIn("Dry run", result)
        self.assertIn("https://raw.githubusercontent.com/k-med/Side-A/v1.2.0/src/side_a.py", result)
        self.assertFalse(self.local_bin.exists())
        self.assertEqual(self.profile.read_text(), "# local\n")
        self.run_cli("--apply", "--side-a-file", self.local_file)
        self.assertIn("Up to date", self.run_cli("--apply"))
        player = self.home / ".local/bin/term-albums"
        self.assertTrue(os.access(player, os.X_OK))
        self.assertEqual(player.read_bytes(), self.local_file.read_bytes())
        self.assertTrue(os.access(self.local_bin / "side-a", os.X_OK))
        self.assertFalse((self.config / "mimeapps.list").exists())
        self.run_cli("--restore", self.backup(), "--apply")
        self.assertFalse(player.exists())
        self.assertEqual(self.profile.read_text(), "# local\n")
        self.assertEqual(self.profile.stat().st_mode & 0o777, 0o600)

    def test_wrong_hash_never_writes(self):
        self.local_file.write_text("wrong release")
        error = self.run_cli("--apply", "--side-a-file", self.local_file, ok=False)
        self.assertIn("SHA-256", error)
        self.assertEqual(self.profile.read_text(), "# local\n")
        self.assertFalse((self.home / ".local").exists())

    def test_http_payload_and_no_dry_run_download(self):
        with patch.dict(os.environ, self.env, clear=True):
            side_a = runpy.run_path(str(self.script))["side_a"]
        args = SimpleNamespace(skip_side_a=False, side_a_file=None, apply=False)
        url = "https://raw.githubusercontent.com/k-med/Side-A/v1.2.0/src/side_a.py"
        data = self.local_file.read_bytes()
        with (
            patch.dict(os.environ, self.env, clear=True),
            patch("urllib.request.urlopen") as fetch,
            patch("sys.stdout", io.StringIO()),
        ):
            side_a(args)
            fetch.assert_not_called()
            args.apply = True
            fetch.return_value = io.BytesIO(data)
            self.assertEqual(side_a(args)[self.local_bin / "term-albums"], (data, 0o755))
            fetch.assert_called_once_with(url, timeout=30)
            fetch.return_value = io.BytesIO(b"wrong release")
            with self.assertRaisesRegex(ValueError, "SHA-256"):
                side_a(args)

    def test_upgrade_verified_player_and_preserve_edits(self):
        self.run_cli("--apply", "--side-a-file", self.local_file)
        player = self.local_bin / "term-albums"
        self.pin(b"new release")
        self.run_cli("--apply", "--side-a-file", self.local_file)
        self.assertEqual(player.read_bytes(), b"new release")
        player.write_bytes(b"my edits")
        self.assertIn("Keeping existing", self.run_cli("--apply"))
        self.assertEqual(player.read_bytes(), b"my edits")

    def test_preserves_external_player_and_pipx_links(self):
        self.local_bin.mkdir(parents=True)
        player = self.local_bin / "side-a"
        player.symlink_to(self.local_file)
        self.assertIn("Keeping existing", self.run_cli("--apply"))
        self.assertTrue(player.is_symlink())
        self.assertFalse((self.local_bin / "term-albums").exists())
        player.unlink()
        self.local_file.chmod(0o755)
        self.local_file.rename(self.home / "side-a")
        self.env["PATH"] = str(self.home)
        self.assertIn("Keeping existing", self.run_cli("--apply"))
        self.assertFalse(player.exists())

    def test_skip_player(self):
        self.run_cli("--apply", "--skip-side-a")
        self.assertFalse((self.local_bin / "side-a").exists())
        self.assertFalse((self.local_bin / "term-albums").exists())
        self.assertTrue((self.local_bin / "term-workspace").exists())

    def test_refuses_symlinks_and_changed_files(self):
        link = self.profile.parent / "keys.txt"
        link.symlink_to(self.profile)
        self.run_cli("--apply", "--skip-side-a", ok=False)
        link.unlink()
        self.run_cli("--apply", "--skip-side-a")
        self.profile.write_text("# keep me")
        self.run_cli("--restore", self.backup(), "--apply", ok=False)
        self.assertEqual(self.profile.read_text(), "# keep me")

    def test_desktop_preserves_other_handlers(self):
        mime = self.config / "mimeapps.list"
        original = "[Default Applications]\ntext/plain=edit.desktop\n[Added Associations]\nimage/png=other.desktop;\n"
        mime.write_text(original)
        apps = self.home / ".local/share/applications"
        apps.mkdir(parents=True)
        (apps / "imv.desktop").touch()
        settings = self.config / "noctalia/settings.json"
        settings.parent.mkdir()
        settings.write_text('{"appLauncher": {"terminalCommand": "alacritty -e"}}')
        self.run_cli("--desktop", "--apply", "--skip-side-a")
        self.assertIn("image/png=imv.desktop", mime.read_text())
        self.assertIn("text/plain=edit.desktop", mime.read_text())
        self.assertIn("image/png=other.desktop;", mime.read_text())
        self.assertEqual(json.loads(settings.read_text())["appLauncher"]["terminalCommand"], "kitty -e")
        self.assertIn("Up to date", self.run_cli("--desktop", "--skip-side-a"))
        self.run_cli("--restore", self.backup(), "--apply")
        self.assertEqual(mime.read_text(), original)
