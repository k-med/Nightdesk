"""Small, synthetic fixtures for the Yazi helpers."""
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
import zipfile


PREVIEW = Path(__file__).resolve().parents[1] / "bin" / "term-preview"


class PreviewTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def office(self, suffix, parts):
        path = self.root / ("meeting notes." + suffix)
        with zipfile.ZipFile(path, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for name, content in parts.items():
                z.writestr(name, content)
        return subprocess.check_output([PREVIEW, "office", path], text=True).strip()

    def test_text_only(self):
        xml = '<w:document xmlns:w="urn:w"><w:p><w:t>First </w:t><w:t>line</w:t></w:p></w:document>'
        self.assertEqual(self.office("docx", {
            "word/document.xml": xml, "word/vbaProject.bin": "ignored",
            "word/_rels/document.xml.rels": "ignored",
        }), "First line")
        self.assertEqual(self.office("odt", {"content.xml": "<doc><p>Hi</p></doc>"}), "Hi")

    def test_numeric_slide_order(self):
        self.assertEqual(self.office("pptx", {
            "ppt/slides/slide10.xml": "<s><p>Last</p></s>",
            "ppt/slides/slide2.xml": "<s><p>First</p></s>",
        }), "Slide 2\nFirst\nSlide 10\nLast")

    def test_sheet_strings_and_values(self):
        sheet = ('<sheet><row><c t="s"><v>0</v></c><c t="inlineStr"><is><t>Apples</t></is></c>'
                 '<c><f>ignored</f><v>12</v></c></row></sheet>')
        self.assertEqual(self.office("xlsx", {
            "xl/sharedStrings.xml": "<sst><si><t>Fruit</t></si></sst>",
            "xl/worksheets/sheet1.xml": sheet,
        }), "Sheet 1\nFruit │ Apples │ 12")

    def test_invalid_or_excessive_content(self):
        for xml in ("<!DOCTYPE doc [<!ENTITY test '123'>]><doc><p>&test;</p></doc>",
                    "<broken>", "A" * (8 * 1024 * 1024 + 1)):
            with self.subTest(length=len(xml)):
                self.assertIn("unavailable", self.office("docx", {"word/document.xml": xml}))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "needs FFmpeg")
    def test_audio_metadata(self):
        path = self.root / "demo track.flac"
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "sine=duration=0.1",
            "-metadata", "artist=Test artist", "-metadata", "title=Test title",
            "-metadata", "album=Test album", "-metadata", "track=3", path,
        ], check=True)
        preview = subprocess.check_output([PREVIEW, "audio", path], text=True)
        for value in ("Test artist", "Test title", "Test album", "FLAC", "#3"):
            self.assertIn(value, preview)


if __name__ == "__main__":
    unittest.main()
