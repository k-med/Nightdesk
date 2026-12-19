"""Album indexing and playback against a synthetic local collection."""

import json
import os
import runpy
import shutil
import subprocess
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "bin" / "term-albums"
app = runpy.run_path(SCRIPT)


@unittest.skipUnless(shutil.which("ffprobe") and shutil.which("ffmpeg"), "needs FFmpeg")
class AlbumTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        cache = patch.dict(os.environ, {"XDG_CACHE_HOME": str(self.root / "cache")})
        cache.start()
        self.addCleanup(cache.stop)

    def track(self, name, number, disc="1/2", artist="Ensemble", duration="2"):
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                f"sine=f=440:d={duration}",
                "-metadata",
                f"album_artist={artist}",
                "-metadata",
                f"artist=Guest {number}",
                "-metadata",
                "album=The Set",
                "-metadata",
                f"track={number}/12",
                "-metadata",
                f"disc={disc}",
                "-metadata",
                f"title={name}",
                str(self.root / (name + ".flac")),
            ],
            check=True,
        )

    def test_compilation_grouping_disc_order_cache_and_filter(self):
        self.track("Final", 1, "2/2")
        self.track("Interlude", 10)
        self.track("Early", 2)
        self.track("Other", 1, artist="Solo")
        (self.root / "corrupt.wav").write_bytes(b"")
        data = json.loads(subprocess.check_output([str(SCRIPT), "--list", str(self.root)]))
        self.assertEqual([entry["artist"] for entry in data], ["Ensemble", "Solo"])
        self.assertEqual([t["title"] for t in data[0]["tracks"]], ["Early", "Interlude", "Final"])
        (self.root / "corrupt.wav").unlink()
        (self.root / "Other.flac").unlink()
        with patch.dict(app["library"].__globals__, probe=None):
            albums = app["library"](self.root)
        self.assertEqual(list(albums), [("Ensemble", "The Set")])

    def test_browse_and_search(self):
        albums = {("A", "Debut"): [], ("A", "Encore"): [], ("B", "Guitar"): []}
        browser = app["Browser"](albums)
        browser.handle("\t", None)
        browser.handle("KEY_DOWN", None)
        self.assertEqual(browser.key, ("A", "Encore"))
        browser.handle("h", None)
        for key in "/guit\n":
            browser.handle(key, None)
        self.assertEqual(browser.key, ("B", "Guitar"))
        self.assertIsNone(browser.query)
        browser.handle("k", None)
        self.assertEqual(browser.key, ("A", "Debut"))

    def test_cover_and_visualizer(self):
        self.track("Intro", 1)
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-f",
                "lavfi",
                "-i",
                "color=c=red:s=64x64",
                "-frames:v",
                "1",
                str(self.root / "Folder.PNG"),
            ],
            check=True,
        )
        album = next(iter(app["library"](self.root).values()))
        self.assertTrue(app["cover"](album).startswith(b"iVBOR"))
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-i",
                album[0]["path"],
                "-i",
                str(self.root / "Folder.PNG"),
                "-map",
                "0:a",
                "-map",
                "1:v",
                "-c",
                "copy",
                "-disposition:v:0",
                "attached_pic",
                str(self.root / "Art.flac"),
            ],
            check=True,
        )
        (self.root / "Folder.PNG").unlink()
        self.assertTrue(app["cover"]([{"path": str(self.root / "Art.flac")}]).startswith(b"iVBOR"))
        spectrum = app["Spectrum"]()
        self.addCleanup(spectrum.stop)
        spectrum.start(album[0]["path"])
        spectrum.proc.wait(timeout=5)
        deadline = time.monotonic() + 2
        while len(spectrum.frames) <= 20 and time.monotonic() < deadline:
            time.sleep(0.01)
        self.assertGreater(len(spectrum.frames), 20)
        self.assertGreater(max(spectrum.at(1)), 8)

    @unittest.skipUnless(shutil.which("mpv"), "needs mpv")
    def test_silent_playback(self):
        self.track("First", 1)
        self.track("Second", 2, duration="25")
        albums = app["library"](self.root)
        player = app["Player"](silent=True)
        self.addCleanup(player.close)
        browser = app["Browser"](albums)

        def wait_for(prop, value):
            timeout = time.monotonic() + 5
            while time.monotonic() < timeout:
                player.poll()
                if player.props.get(prop) == value:
                    return
                time.sleep(0.05)
            self.fail(f"Expected {prop}={value}, got {player.props}")

        browser.handle("\n", player)
        wait_for("idle-active", False)
        wait_for("playlist-pos", 0)
        wait_for("playlist-pos", 1)  # continuous play without a key press
        browser.handle(" ", player)
        wait_for("pause", True)
        browser.handle("-", player)
        wait_for("volume", 80)
        browser.handle("p", player)
        wait_for("playlist-pos", 0)
        browser.handle("n", player)
        wait_for("playlist-pos", 1)
