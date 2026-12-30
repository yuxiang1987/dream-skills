"""Unit tests for gzh-webchat-cover circular Mengge stamp post-processing."""
from pathlib import Path
import importlib.util
import tempfile
import unittest

from PIL import Image

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "stamp_cover.py"
SPEC = importlib.util.spec_from_file_location("stamp_cover", SCRIPT_PATH)
assert SPEC and SPEC.loader
STAMP_COVER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(STAMP_COVER)


class StampCoverTest(unittest.TestCase):
    def test_dark_and_light_cover_stamp_and_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            for name, bg_color, expected_bar in (
                ("dark", (15, 23, 42), (56, 189, 248)),
                ("light", (250, 204, 21), (2, 132, 199)),
            ):
                with self.subTest(case=name):
                    src = tmp_dir / f"{name}_raw.png"
                    dst = tmp_dir / f"{name}_cover.png"
                    Image.new("RGB", (1600, 900), bg_color).save(src)

                    out_path, preview_path = STAMP_COVER.process_cover(src, dst)
                    self.assertTrue(out_path.is_file())
                    self.assertIsNotNone(preview_path)
                    assert preview_path is not None
                    self.assertTrue(preview_path.is_file())

                    with Image.open(out_path) as cover, Image.open(preview_path) as preview:
                        self.assertEqual(cover.size, (900, 383))
                        self.assertEqual(preview.size, (383, 383))

                        # Verify bottom sky-blue hairline matches backdrop contrast mode
                        self.assertEqual(cover.getpixel((450, 382)), expected_bar)

                        # Verify top-right stamp modified pixels vs solid background
                        corner = cover.crop((780, 0, 900, 120))
                        getter = getattr(corner, "get_flattened_data", corner.getdata)
                        changed = sum(1 for px in getter() if px != bg_color)
                        self.assertGreater(changed, 1500)

    def test_disable_bottom_bar_and_preview(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            src = tmp_dir / "raw.png"
            dst = tmp_dir / "cover.png"
            bg = (245, 245, 245)
            Image.new("RGB", (900, 383), bg).save(src)

            out_path, preview_path = STAMP_COVER.process_cover(
                src, dst, bottom_bar=False, export_square_preview=False
            )
            self.assertIsNone(preview_path)
            with Image.open(out_path) as cover:
                self.assertEqual(cover.getpixel((450, 382)), bg)


if __name__ == "__main__":
    unittest.main()
