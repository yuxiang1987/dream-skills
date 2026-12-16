"""Automated unit tests for gzh-svg-intro engine, micro-3D primitives, SMIL validation, and contact sheet."""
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

    def test_font_engine_converts_text_to_closed_svg_path_and_centers(self):
        path_tag = self.fe.text("程序员梦哥 76.29%", 18, 20, 50, "#1E6FFF", bold=True)
        self.assertTrue(path_tag.startswith('<path d="M'))
        self.assertTrue(path_tag.endswith('" fill="#1E6FFF"/>'))
        self.assertNotIn("<text", path_tag)

        w = self.fe.text_width("Hunger G", 16, bold=True)
        self.assertGreater(w, 40.0)
        centered = self.fe.centered_text("Hunger G", 16, 600, 110, "#1E6FFF", bold=True)
        self.assertTrue(centered.startswith('<path d="M'))

    def test_smil_and_micro_3d_primitives(self):
        stroke_anim = kit.smil_stroke_draw(120, 0.25, 0.45, dur="6s", erase_start=0.60, erase_end=0.70)
        self.assertIn('attributeName="stroke-dashoffset"', stroke_anim)
        self.assertIn("-120.0", stroke_anim)
        self.assertIn('dur="6s"', stroke_anim)

        win = kit.smil_window(0.25, 0.75, fade=0.01, dur="5s")
        self.assertIn('dur="5s"', win)
        self.assertIn("0;0.250;0.260;0.750;0.760;1", win)

        multi_t = kit.smil_transform_multi(
            "translate",
            ["0 -80", "0 -80", "0 0", "0 -6", "0 0"],
            [0.0, 0.3, 0.5, 0.55, 1.0],
            ["0 0 1 1", "0.55 0 0.85 0.45", "0.23 1 0.32 1", "0.45 0 0.55 1"],
            dur="5s",
        )
        self.assertIn("0.55 0 0.85 0.45;0.23 1 0.32 1", multi_t)

        multi_a = kit.smil_attr_multi(
            "r", ["4", "12", "8"], [0.0, 0.5, 1.0], ["0.23 1 0.32 1", "0.45 0 0.55 1"], dur="5s"
        )
        self.assertIn('attributeName="r"', multi_a)

        rot = kit.rotate_around(100, 100, "0;45;0", "0;.5;1", "<rect/>", dur="5s")
        skew = kit.skew_around("skewY", 400, 110, "0;-12;0", "0;.5;1", "<rect/>", dur="5s")
        flip = kit.flip_3d(500, 110, '<circle cx="500" cy="110" r="10" fill="#1E6FFF"/>', dur="5s")
        shadow = kit.ground_shadow(500, 170, 60)
        box = kit.iso_box(500, 110, 40, 20, 28)
        scan = kit.scan_bar(420, 60, 150, 160, 0.25, 0.55, dur="5s")
        cursor = kit.cursor_click([(0.3, 450, 100), (0.6, 560, 130)], click_times=[0.35, 0.65], dur="5s")
        recoil = kit.launch_recoil(300, 110, "<rect/>", dur="5s")
        fountain = kit.particle_fountain(300, 110, [("<circle r='3'/>", 120, -40, 20)], dur="5s")
        bounce = kit.stagger_bounce(["<circle r='5'/>", "<circle r='5'/>"], dur="5s")
        ripple = kit.ripple_pulse(500, 110, dur="5s")
        motion = kit.smil_motion("M300,110 C400,50 600,160 800,110", "<circle r='5'/>", dur="5s")
        grid = kit.perspective_grid(400, 120, 190, 120, 260)

        stage_inner = (
            grid + shadow + box + rot + skew + flip + scan + cursor
            + recoil + fountain + bounce + ripple + motion
            + kit.check_badge(920, 110, 14, 0.78, dur="5s")
        )
        svg = kit.assemble_svg(kit.wrap_stage(stage_inner, dur="5s"), "微立体测试片头", dur="5s")
        self.assertEqual(kit.validate_svg_compliance(svg), [])
        self.assertEqual(kit.detect_svg_dur(svg), 5.0)
        self.assertIn('viewBox="0 0 1246 220"', svg)

    def test_validate_catches_smil_syntax_mismatch(self):
        base = kit.assemble_svg(kit.wrap_stage('<circle cx="500" cy="110" r="10" fill="#1E6FFF"/>', dur="6s"), "校验测试", dur="6s")
        self.assertEqual(kit.validate_svg_compliance(base), [])

        bad_vals = base.replace(
            "</svg>",
            '<circle cx="500" cy="110" r="5"><animate attributeName="r" values="5;10" keyTimes="0;0.5;1" dur="6s" repeatCount="indefinite"/></circle></svg>',
        )
        errs = kit.validate_svg_compliance(bad_vals)
        self.assertTrue(any("段数不一致" in e for e in errs), errs)

        bad_splines = base.replace(
            "</svg>",
            '<circle cx="500" cy="110" r="5"><animate attributeName="r" values="5;10;5" keyTimes="0;0.5;1" dur="6s" calcMode="spline" keySplines="0.45 0 0.55 1" repeatCount="indefinite"/></circle></svg>',
        )
        errs2 = kit.validate_svg_compliance(bad_splines)
        self.assertTrue(any("keySplines" in e for e in errs2), errs2)

        bad_mono = base.replace(
            "</svg>",
            '<circle cx="500" cy="110" r="5"><animate attributeName="r" values="5;10;5" keyTimes="0;0.8;0.4;1" dur="6s" repeatCount="indefinite"/></circle></svg>',
        )
        errs3 = kit.validate_svg_compliance(bad_mono)
        self.assertTrue(any("单调" in e for e in errs3), errs3)

        minimal_svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="1246" height="220" viewBox="0 0 1246 220">'
            '<circle cx="600" cy="110" r="12" fill="#1E6FFF">'
            '<animate attributeName="r" values="12;20;12" keyTimes="0;0.5;1" dur="4s" repeatCount="indefinite"/>'
            '</circle></svg>'
        )
        self.assertEqual(kit.validate_svg_compliance(minimal_svg), [])

        forbidden_svg = minimal_svg.replace("</svg>", "<defs></defs></svg>")
        errs4 = kit.validate_svg_compliance(forbidden_svg)
        self.assertTrue(any("<defs>" in e for e in errs4), errs4)

    def test_save_intro_bundle_preview_dur_and_cli_validate(self):
        stage_inner = (
            kit.ground_shadow(620, 170, 50)
            + kit.scale_around(620, 110, "0.8;1.05;1", "0;.4;1", kit.iso_box(620, 100, 36, 18, 26), dur="5.5s")
        )
        svg = kit.assemble_svg(kit.wrap_stage(stage_inner, dur="5.5s"), "5.5秒测试片头", dur="5.5s")

        with tempfile.TemporaryDirectory() as tmp:
            out_svg = Path(tmp) / "intro.svg"
            out_html = Path(tmp) / "preview.html"
            info = kit.save_intro_bundle(svg, out_svg, out_html, title="测试片头")
            self.assertTrue(out_svg.is_file())
            self.assertTrue(out_html.is_file())
            self.assertEqual(info["dur"], 5.5)
            html = out_html.read_text(encoding="utf-8")
            self.assertIn("5.5s 循环", html)
            self.assertIn("一键复制片头", html)

            out_html2 = Path(tmp) / "preview2.html"
            out_sheet = Path(tmp) / "sheet.png"
            cmd = [
                sys.executable,
                str(SCRIPT),
                "--validate",
                str(out_svg),
                "--out-preview",
                str(out_html2),
                "--title",
                "CLI 校验预览",
            ]
            if kit._find_browser():
                cmd.extend(["--contact-sheet", str(out_sheet), "--frames", "6"])
            res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True)
            self.assertTrue(out_html2.is_file())
            self.assertIn('"valid": true', res.stdout)
            if kit._find_browser():
                self.assertTrue(out_sheet.is_file())
                self.assertGreater(out_sheet.stat().st_size, 5000)


if __name__ == "__main__":
    unittest.main()
