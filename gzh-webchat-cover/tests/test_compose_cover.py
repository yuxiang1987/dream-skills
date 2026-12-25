"""Consumer-visible title preservation, overflow, asset, and crop checks."""
import importlib.util
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image, ImageDraw, ImageFont

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_DIR / "scripts" / "compose_cover.py"
CROP_SCRIPT = SKILL_DIR / "scripts" / "crop_preview.py"
spec = importlib.util.spec_from_file_location("compose_cover", SCRIPT)
cover = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cover)


class ComposeCoverTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.font = cover.find_font(True)
            cls.subfont = cover.find_font(False)
        except SystemExit:
            raise unittest.SkipTest("Chinese fonts unavailable")

    def test_wrap_preserves_every_character(self):
        text = "用人工智能做一个完整的视频创作教程"
        draw = ImageDraw.Draw(Image.new("RGB", (900, 383)))
        lines = cover.wrap(draw, text, ImageFont.truetype(self.font, 48), 405)
        self.assertEqual("".join(lines), text)
        self.assertGreater(len(lines), 2)

    def test_cli_reports_overflow_without_creating_image(self):
        with tempfile.TemporaryDirectory() as tmp:
            bg, out = Path(tmp) / "bg.png", Path(tmp) / "cover.png"
            Image.new("RGB", (900, 383), "black").save(bg)
            env = {**os.environ, "PYTHONUTF8": "1"}
            result = subprocess.run([sys.executable, str(SCRIPT), "--background", str(bg),
                                     "--output", str(out), "--title", "用人工智能做一个完整的视频创作教程",
                                     "--font", self.font, "--subtitle-font", self.subfont],
                                    capture_output=True, text=True, encoding="utf-8", env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("超过两行", result.stderr)
            self.assertFalse(out.exists())

    def test_mengge_avatar_asset_and_skill_contract(self):
        avatar = SKILL_DIR / "assets" / "mengge-avatar.png"
        self.assertTrue(avatar.is_file(), "Missing Mengge IP avatar asset")
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("assets/mengge-avatar.png", skill_md)
        self.assertIn("脱离标题可识别", skill_md)
        self.assertIn("1:1 居中缩略图不切字", skill_md)
        self.assertIn("references/style-dna.md", skill_md)
        self.assertIn("references/changelog.md", skill_md)
        self.assertIn("tests/cover-cases.md", skill_md)

    def test_crop_preview_generates_three_ratios(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "cover.png"
            outdir = Path(tmp) / "crops"
            Image.new("RGB", (900, 383), "#FAF6EE").save(src)
            env = {**os.environ, "PYTHONUTF8": "1"}
            result = subprocess.run([sys.executable, str(CROP_SCRIPT), "--cover", str(src), "--outdir", str(outdir)],
                                    capture_output=True, text=True, encoding="utf-8", env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((outdir / "cover-1x1.png").is_file())
            self.assertTrue((outdir / "cover-16x9.png").is_file())
            self.assertTrue((outdir / "cover-3x4.png").is_file())


if __name__ == "__main__":
    unittest.main()
