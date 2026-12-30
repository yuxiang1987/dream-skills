"""Unit tests for gzh-webchat-cover standardization and 1:1 preview script."""
from pathlib import Path
import importlib.util
import tempfile
import unittest

from PIL import Image

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "prepare_cover.py"
SPEC = importlib.util.spec_from_file_location("prepare_cover", SCRIPT_PATH)
assert SPEC and SPEC.loader
PREPARE_COVER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PREPARE_COVER)


class PrepareCoverTest(unittest.TestCase):
    def test_clean_cover_and_square_preview_without_stamp(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "raw.png"
            dst = tmp_dir / "cover.png"
            bg = (245, 247, 250)
            Image.new("RGB", (1600, 900), bg).save(src)

            out_path, preview_path = PREPARE_COVER.prepare_cover(src, dst)
            self.assertTrue(out_path.is_file())
            self.assertIsNotNone(preview_path)
            assert preview_path is not None
            self.assertTrue(preview_path.is_file())

            with Image.open(out_path) as cover, Image.open(preview_path) as preview:
                self.assertEqual(cover.size, (900, 383))
                self.assertEqual(preview.size, (383, 383))
                # Top-right corner must remain clean (no stamp)
                self.assertEqual(cover.getpixel((840, 40)), bg)
                # Bottom edge remains clean by default
                self.assertEqual(cover.getpixel((450, 382)), bg)

    def test_optional_bottom_bar_and_no_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "raw.png"
            dst = tmp_dir / "cover.png"
            Image.new("RGB", (900, 383), (20, 24, 34)).save(src)

            out_path, preview_path = PREPARE_COVER.prepare_cover(
                src, dst, bottom_bar=True, export_square_preview=False
            )
            self.assertIsNone(preview_path)
            with Image.open(out_path) as cover:
                self.assertEqual(cover.getpixel((450, 382)), PREPARE_COVER.BOTTOM_BAR_COLOR)


if __name__ == "__main__":
    unittest.main()
