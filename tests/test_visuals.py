"""Side A renderer checks, independent of the terminal, audio device and library."""
import runpy
import unittest
from pathlib import Path
from types import SimpleNamespace

app = runpy.run_path(Path(__file__).resolve().parents[1] / "bin/term-albums")


class VisualTests(unittest.TestCase):
    def render(self, mode, width=104, height=8, seconds=1.5, level=25, rich=True):
        cells = {}

        def put(y, x, glyph, color):
            self.assertIn(y, range(3, 3 + height))
            self.assertIn(x, range(2, 2 + width))
            self.assertTrue(0 < color < 64)
            self.assertEqual(len(glyph), 1)
            cells[(y, x)] = (glyph, color)

        spectrum = SimpleNamespace(at=lambda t: bytes([level] * app["BINS"]))
        app["draw_visual"](put, 2, 3, width, height, spectrum, seconds, mode, rich)
        return cells

    def test_sizes_colors_and_silence(self):
        for view in ("prism", "pulse", "drift"):
            for w, h in ((44, 2), (121, 6), (140, 29)):
                with self.subTest(view=view, width=w, height=h):
                    rendered = self.render(view, w, h)
                    self.assertGreater(len({v[1] for v in rendered.values()}), 4)
                    self.assertLess(max(v[1] for v in self.render(view, w, h, rich=False).values()), 7)
                    self.assertEqual(self.render(view, w, h, level=1), {})
        self.assertFalse(self.render("off"))

    def test_time_and_energy(self):
        for view in ("prism", "pulse", "drift"):
            self.assertEqual(self.render(view), self.render(view))
            self.assertNotEqual(self.render(view), self.render(view, level=10))
        self.assertNotEqual(self.render("drift"), self.render("drift", seconds=2))

    def test_toggle_and_browse(self):
        browser = app["Browser"]({("A", "Set"): []})
        browser.handle("f", None)
        self.assertTrue(browser.focused)
        for view in ("drift", "pulse", "off"):
            browser.handle("v", None)
            self.assertEqual(browser.mode, view)
        self.assertFalse(browser.focused)
        browser.handle("f", None)
        self.assertEqual(browser.mode, "prism")
        browser.handle("/", None)
        self.assertFalse(browser.focused)
