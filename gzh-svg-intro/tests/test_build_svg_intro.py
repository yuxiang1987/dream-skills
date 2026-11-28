"""Automated unit tests for gzh-svg-intro engine and SMIL primitives."""
import importlib.util
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SKILL_DIR = Path(__file__).resolve().parents[1]
SCRIPT = SKILL_DIR / "scripts" / "build_svg_intro.py"
spec = importlib.util.spec_from_file_location("build_svg_intro", SCRIPT)
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)


class BuildSvgIntroTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fe = kit.FontEngine()

    def test_font_engine_converts_text_to_closed_svg_path(self):
        path_tag = self.fe.text("程序员梦哥 76.29%", 18, 20, 50, "#1E6FFF", bold=True)
        self.assertTrue(path_tag.startswith('<path d="M'))
        self.assertTrue(path_tag.endswith('" fill="#1E6FFF"/>'))
        self.assertNotIn("<text", path_tag)

    def test_smil_primitives_and_custom_stage_assembly(self):
        stroke_anim = kit.smil_stroke_draw(120, 0.25, 0.45, dur="6s", erase_start=0.60, erase_end=0.70)
        self.assertIn('attributeName="stroke-dashoffset"', stroke_anim)
        self.assertIn("-120.0", stroke_anim)
        self.assertIn('dur="6s"', stroke_anim)

        rot = kit.rotate_around(100, 100, "0;45;0", "0;.5;1", "<rect/>", dur="5s")
        self.assertIn('type="rotate"', rot)
        self.assertIn('dur="5s"', rot)

        skew = kit.skew_around("skewY", 400, 110, "0;-12;0", "0;.5;1", "<rect/>", dur="6s")
        self.assertIn('type="skewY"', skew)

        recoil = kit.launch_recoil(300, 110, "<rect/>", dur="5.5s")
        self.assertIn("0.55 0 0.85 0.45", recoil)

        fountain = kit.particle_fountain(300, 110, [("<circle r='3'/>", 120, -40, 20)], dur="5s")
        self.assertIn('dur="5s"', fountain)

        bounce = kit.stagger_bounce(["<circle r='5'/>", "<circle r='5'/>"], dur="5s")
        self.assertIn("-6.4", bounce)

        ripple = kit.ripple_pulse(500, 110, dur="6s")
        self.assertIn('attributeName="r"', ripple)

        motion = kit.smil_motion("M300,110 C400,50 600,160 800,110", "<circle r='5'/>", dur="6s")
        self.assertIn("<animateMotion ", motion)

        grid = kit.perspective_grid(400, 120, 190, 120, 260)
        self.assertIn('stroke="#CBD5E1"', grid)

        stage_inner = (
            grid
            + rot
            + self.fe.text("自定义专属舞台", 16, 480, 110, "#1E6FFF", bold=True)
            + kit.check_badge(920, 110, 16, 0.78)
        )
        svg = kit.assemble_svg(kit.wrap_stage(stage_inner), "自定义测试片头")
        self.assertEqual(kit.validate_svg_compliance(svg), [])
        self.assertIn('viewBox="0 0 1246 220"', svg)

    def test_save_intro_bundle_and_cli_validate(self):
        stage_inner = (
            kit.scale_around(500, 110, "0.8;1.05;1", "0;.4;1", '<circle cx="500" cy="110" r="30" fill="#1E6FFF"/>')
            + self.fe.text("测试片头", 18, 600, 115, "#0F172A", bold=True)
            + kit.check_badge(760, 110, 15, 0.75)
        )
        svg = kit.assemble_svg(kit.wrap_stage(stage_inner), "测试片头")

        with tempfile.TemporaryDirectory() as tmp:
            out_svg = Path(tmp) / "intro.svg"
            out_html = Path(tmp) / "preview.html"
            info = kit.save_intro_bundle(svg, out_svg, out_html, title="测试片头")
            self.assertTrue(out_svg.is_file())
            self.assertTrue(out_html.is_file())
            self.assertGreater(info["animate"], 30)
            html = out_html.read_text(encoding="utf-8")
            self.assertIn("一键复制片头", html)
            self.assertIn("<svg ", html)

            out_html2 = Path(tmp) / "preview2.html"
            res = subprocess.run(
                [
                    sys.executable,
                    str(SCRIPT),
                    "--validate",
                    str(out_svg),
                    "--out-preview",
                    str(out_html2),
                    "--title",
                    "CLI 校验预览",
                ],
                capture_output=True,
                text=True,
                encoding="utf-8",
                check=True,
            )
            self.assertTrue(out_html2.is_file())
            self.assertIn('"valid": true', res.stdout)


if __name__ == "__main__":
    unittest.main()
