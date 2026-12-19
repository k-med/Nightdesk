from pathlib import Path
import json
import os
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "install.py"


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.config = self.home / ".config"
        self.env = dict(HOME=tmp.name, PATH=os.environ["PATH"])
        self.profile = self.config / "kitty/kitty.conf"
        self.profile.parent.mkdir(parents=True)
        self.profile.write_text("# local\n")
        self.profile.chmod(0o600)

    def run_cli(self, *args, ok=True):
        p = subprocess.run([SCRIPT, *args], env=self.env, text=True, capture_output=True)
        self.assertEqual(p.returncode == 0, ok, p.stderr)
        return p.stdout

    def backup(self):
        return next((self.home / ".local/state/terminal/backups").iterdir()).name

    def test_default_dry_run_idempotent_restore(self):
        self.assertIn("Dry run", self.run_cli())
        self.assertEqual(self.profile.read_text(), "# local\n")
        self.run_cli("--apply")
        self.assertIn("Up to date", self.run_cli("--apply"))
        player = self.home / ".local/bin/term-albums"
        self.assertTrue(os.access(player, os.X_OK))
        self.assertFalse((self.config / "mimeapps.list").exists())
        self.run_cli("--restore", self.backup(), "--apply")
        self.assertFalse(player.exists())
        self.assertEqual(self.profile.read_text(), "# local\n")
        self.assertEqual(self.profile.stat().st_mode & 0o777, 0o600)

    def test_refuses_symlinks_and_changed_files(self):
        link = self.profile.parent / "keys.txt"
        link.symlink_to(self.profile)
        self.run_cli("--apply", ok=False)
        link.unlink()
        self.run_cli("--apply")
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
        self.run_cli("--desktop", "--apply")
        self.assertIn("image/png=imv.desktop", mime.read_text())
        self.assertIn("text/plain=edit.desktop", mime.read_text())
        self.assertIn("image/png=other.desktop;", mime.read_text())
        self.assertEqual(json.loads(settings.read_text())["appLauncher"]["terminalCommand"], "kitty -e")
        self.assertIn("Up to date", self.run_cli("--desktop"))
        self.run_cli("--restore", self.backup(), "--apply")
        self.assertEqual(mime.read_text(), original)
