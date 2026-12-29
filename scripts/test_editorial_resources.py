"""Check that the shipped skills expose discoverable local resources.

Behavioral checks are the synthetic requests in each skill's tests/ directory;
these automated checks verify packaging, not editorial judgment.
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
EDITORIAL_SKILLS = ("wechat-article-writing", "gzh-final-check", "gzh-svg-intro", "gzh-pixel-illustrations")


class EditorialResourcesTest(unittest.TestCase):
    def test_local_markdown_links_resolve(self):
        for name in EDITORIAL_SKILLS:
            for page in (ROOT / name).rglob("*.md"):
                for target in re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8")):
                    if "://" in target or target.startswith("#"):
                        continue
                    with self.subTest(page=page, target=target):
                        resource = (page.parent / target.split("#")[0]).resolve()
                        self.assertTrue(resource.is_relative_to((ROOT / name).resolve()),
                                        "Installed skills must not depend on external local files")
                        self.assertTrue(resource.is_file())

    def test_behavior_cases_are_discoverable(self):
        for name in EDITORIAL_SKILLS:
            folder = ROOT / name
            entry = (folder / "SKILL.md").read_text(encoding="utf-8")
            cases = list((folder / "tests").glob("*.md"))
            self.assertTrue(cases, name)
            for case in cases:
                with self.subTest(case=case):
                    self.assertIn(f"]({case.relative_to(folder).as_posix()})", entry)
                    self.assertTrue(case.read_text(encoding="utf-8").strip())

    def test_bilingual_indexes_link_both_skills(self):
        for index in ("README.md", "README.en.md"):
            content = (ROOT / index).read_text(encoding="utf-8")
            for name in EDITORIAL_SKILLS:
                with self.subTest(index=index, skill=name):
                    self.assertIn(f"]({name}/SKILL.md)", content)

    def test_prepublish_distribution_gates_present(self):
        checks = {
            "gzh-topic-planning/SKILL.md": ("撞车窗口", "纯模型能力秀与加热撬动预警"),
            "gzh-topic-planning/tests/editorial-cases.md": ("撞车", "加热难撬动自然流"),
            "wechat-article-writing/SKILL.md": ("时效词", "撞车高峰"),
            "wechat-article-writing/references/title-design.md": ("时效词与悬念保质期", "利益锚点"),
            "wechat-article-writing/tests/editorial-cases.md": ("首发测试", "失真时效词"),
            "gzh-webchat-cover/SKILL.md": ("脱离标题可识别", "1:1 居中缩略图不切字"),
            "gzh-webchat-cover/tests/cover-cases.md": ("脱离标题", "crop_preview.py"),
            "gzh-final-check/SKILL.md": ("发布与分发风险体检", "发前分发风险预警"),
            "gzh-final-check/tests/review-cases.md": ("发前分发风险预警", "深夜冷启动"),
        }
        for rel_path, keywords in checks.items():
            text = (ROOT / rel_path).read_text(encoding="utf-8")
            for kw in keywords:
                with self.subTest(file=rel_path, keyword=kw):
                    self.assertIn(kw, text)

    def test_writing_and_review_structure_gates_present(self):
        checks = {
            "wechat-article-writing/SKILL.md": (
                "受众目标",
                "直击读者痛点",
                "切入当下热点",
                "层层递进",
                "金句",
            ),
            "wechat-article-writing/tests/editorial-cases.md": (
                "受众目标",
                "层层递进",
                "自然金句",
            ),
            "gzh-final-check/SKILL.md": (
                "开头痛点或热点与受众目标",
                "结构层层递进",
                "观点与金句",
            ),
            "gzh-final-check/tests/review-cases.md": (
                "受众目标",
                "层层递进",
                "自然金句",
            ),
        }
        for rel_path, keywords in checks.items():
            text = (ROOT / rel_path).read_text(encoding="utf-8")
            for kw in keywords:
                with self.subTest(file=rel_path, keyword=kw):
                    self.assertIn(kw, text)



    def test_pixel_illustrations_assets_and_brand_gates(self):
        folder = ROOT / "gzh-pixel-illustrations"
        self.assertTrue((folder / "assets/mengge-avatar.png").is_file())
        self.assertTrue((folder / "assets/style-reference-sample.jpg").is_file())
        self.assertTrue((folder / "agents/openai.yaml").is_file())
        self.assertTrue((folder / "scripts/transparent_window.py").is_file())
        skill_text = (folder / "SKILL.md").read_text(encoding="utf-8")
        for kw in (
            "mengge-avatar.png",
            "style-reference-sample.jpg",
            "标题栏最左侧",
            "无外围背景",
            "细像素边框",
            "不加任何署名或水印",
            "scripts/transparent_window.py",
        ):
            with self.subTest(keyword=kw):
                self.assertIn(kw, skill_text)

    def test_pixel_transparent_window_script(self):
        import importlib.util
        import tempfile
        from PIL import Image, ImageDraw

        script_path = ROOT / "gzh-pixel-illustrations/scripts/transparent_window.py"
        spec = importlib.util.spec_from_file_location("transparent_window", script_path)
        mod = importlib.util.module_from_spec(spec)
        assert spec and spec.loader
        spec.loader.exec_module(mod)

        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "sample.png"
            dst = Path(tmp) / "out.png"
            # Build synthetic white backdrop (100x80) with closed blue border window (20..80, 15..65)
            im = Image.new("RGB", (100, 80), (255, 255, 255))
            draw = ImageDraw.Draw(im)
            draw.rectangle([20, 15, 79, 64], fill=(255, 255, 255), outline=(53, 138, 239), width=2)
            # Carve 2px stepped transparent corners on window exterior
            for cx, cy in ((20, 15), (79, 15), (20, 64), (79, 64)):
                im.putpixel((cx, cy), (255, 255, 255))
            im.save(src)

            size = mod.make_window_transparent(src, dst)
            self.assertEqual(size, (60, 50))
            out = Image.open(dst).convert("RGBA")
            # Stepped exterior corner must be transparent
            self.assertEqual(out.getpixel((0, 0))[3], 0)
            # Border pixel must be opaque blue
            self.assertEqual(out.getpixel((10, 0))[3], 255)
            # Interior white pixel must remain 100% opaque white
            self.assertEqual(out.getpixel((30, 25)), (255, 255, 255, 255))


if __name__ == "__main__":
    unittest.main()
