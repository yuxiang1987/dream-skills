"""公众号 SVG 片头动画构建引擎（纯内嵌 SVG + SMIL，零 <text>/<image>/<script>/<defs>）。

用法：
1. 作为 Python 模块导入，为每篇文章从零编写专属道具与物理动作舞台：
   from build_svg_intro import (
       FontEngine, smil_opacity, smil_attr, smil_stroke_draw, smil_motion,
       smil_transform, scale_around, rotate_around, skew_around,
       launch_recoil, particle_fountain, stagger_bounce, ripple_pulse,
       perspective_grid, check_badge, wrap_stage, assemble_svg, save_intro_bundle,
   )

2. 作为 CLI 校验已生成的 .svg 文件或补生成交互预览页：
   python scripts/build_svg_intro.py --validate intro.svg --out-preview preview.html --title "文章标题"
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import struct

SKILL_ROOT = Path(__file__).resolve().parents[1]
OPENER_ASSET = SKILL_ROOT / "assets" / "brand-opener.svg.frag"
W = 1246
H = 220
DUR = "8s"


def escape_xml(value: str) -> str:
    return (
        str(value)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
    )


class TrueTypeSVG:
    """Zero-dependency TrueType (.ttf/.ttc) outline extractor -> SVG <path>."""

    def __init__(self, path: str | Path, font_index: int = 0):
        self.data = Path(path).read_bytes()
        if self.data[:4] == b"ttcf":
            num_fonts = struct.unpack(">I", self.data[8:12])[0]
            off = struct.unpack(f">{num_fonts}I", self.data[12 : 12 + 4 * num_fonts])[font_index]
        else:
            off = 0
        num_tables = struct.unpack(">H", self.data[off + 4 : off + 6])[0]
        self.tables: dict[str, tuple[int, int]] = {}
        for i in range(num_tables):
            p = off + 12 + i * 16
            tag, _, toff, tlen = struct.unpack(">4sIII", self.data[p : p + 16])
            self.tables[tag.decode("latin1")] = (toff, tlen)
        head_off, _ = self.tables["head"]
        self.upem = struct.unpack(">H", self.data[head_off + 18 : head_off + 20])[0]
        self.idx_fmt = struct.unpack(">h", self.data[head_off + 50 : head_off + 52])[0]
        hhea_off, _ = self.tables["hhea"]
        self.num_hmetrics = struct.unpack(">H", self.data[hhea_off + 34 : hhea_off + 36])[0]
        maxp_off, _ = self.tables["maxp"]
        self.num_glyphs = struct.unpack(">H", self.data[maxp_off + 4 : maxp_off + 6])[0]
        self._load_loca()
        self._load_hmtx()
        self._load_cmap()
        self._cache: dict[int, list[list[tuple[float, float, bool]]]] = {}

    def _load_loca(self) -> None:
        off, _ = self.tables["loca"]
        n = self.num_glyphs + 1
        if self.idx_fmt == 0:
            self.loca = [x * 2 for x in struct.unpack(f">{n}H", self.data[off : off + 2 * n])]
        else:
            self.loca = list(struct.unpack(f">{n}I", self.data[off : off + 4 * n]))

    def _load_hmtx(self) -> None:
        off, _ = self.tables["hmtx"]
        self.adv = []
        for i in range(self.num_hmetrics):
            aw, _ = struct.unpack(">Hh", self.data[off + i * 4 : off + i * 4 + 4])
            self.adv.append(aw)
        last = self.adv[-1] if self.adv else self.upem
        while len(self.adv) < self.num_glyphs:
            self.adv.append(last)

    def _load_cmap(self) -> None:
        off, _ = self.tables["cmap"]
        _, num_sub = struct.unpack(">HH", self.data[off : off + 4])
        sub_off = None
        for i in range(num_sub):
            pid, _, soff = struct.unpack(">HHI", self.data[off + 4 + i * 8 : off + 12 + i * 8])
            fmt = struct.unpack(">H", self.data[off + soff : off + soff + 2])[0]
            if fmt == 12:
                sub_off = off + soff
                break
            if fmt == 4 and pid in (0, 3):
                sub_off = off + soff
        self.cmap: dict[int, int] = {}
        if sub_off is None:
            return
        fmt = struct.unpack(">H", self.data[sub_off : sub_off + 2])[0]
        if fmt == 12:
            num_groups = struct.unpack(">I", self.data[sub_off + 12 : sub_off + 16])[0]
            p = sub_off + 16
            for _ in range(num_groups):
                sc, ec, sg = struct.unpack(">III", self.data[p : p + 12])
                for c in range(sc, ec + 1):
                    self.cmap[c] = sg + (c - sc)
                p += 12
        elif fmt == 4:
            seg_count = struct.unpack(">H", self.data[sub_off + 6 : sub_off + 8])[0] // 2
            p = sub_off + 14
            end_c = struct.unpack(f">{seg_count}H", self.data[p : p + 2 * seg_count])
            p += 2 * seg_count + 2
            start_c = struct.unpack(f">{seg_count}H", self.data[p : p + 2 * seg_count])
            p += 2 * seg_count
            delta = struct.unpack(f">{seg_count}h", self.data[p : p + 2 * seg_count])
            p += 2 * seg_count
            ro_pos = p
            ro = struct.unpack(f">{seg_count}H", self.data[p : p + 2 * seg_count])
            for i in range(seg_count):
                for c in range(start_c[i], end_c[i] + 1):
                    if c == 0xFFFF:
                        continue
                    if ro[i] == 0:
                        gid = (c + delta[i]) & 0xFFFF
                    else:
                        gpos = ro_pos + i * 2 + ro[i] + (c - start_c[i]) * 2
                        gid = struct.unpack(">H", self.data[gpos : gpos + 2])[0]
                        if gid != 0:
                            gid = (gid + delta[i]) & 0xFFFF
                    self.cmap[c] = gid

    def _glyph_contours(self, gid: int) -> list[list[tuple[float, float, bool]]]:
        if gid in self._cache:
            return self._cache[gid]
        glyf_off, _ = self.tables["glyf"]
        s, e = self.loca[gid], self.loca[gid + 1]
        if s == e:
            self._cache[gid] = []
            return []
        p = glyf_off + s
        num_c = struct.unpack(">h", self.data[p : p + 2])[0]
        p += 10
        if num_c >= 0:
            ends = struct.unpack(f">{num_c}H", self.data[p : p + 2 * num_c])
            p += 2 * num_c
            inst_len = struct.unpack(">H", self.data[p : p + 2])[0]
            p += 2 + inst_len
            num_pts = ends[-1] + 1
            flags: list[int] = []
            while len(flags) < num_pts:
                fl = self.data[p]
                p += 1
                flags.append(fl)
                if fl & 8:
                    rep = self.data[p]
                    p += 1
                    flags.extend([fl] * rep)
            xs, ys = [], []
            x = 0
            for fl in flags:
                if fl & 2:
                    dx = self.data[p]
                    p += 1
                    x += dx if (fl & 16) else -dx
                elif not (fl & 16):
                    x += struct.unpack(">h", self.data[p : p + 2])[0]
                    p += 2
                xs.append(x)
            y = 0
            for fl in flags:
                if fl & 4:
                    dy = self.data[p]
                    p += 1
                    y += dy if (fl & 32) else -dy
                elif not (fl & 32):
                    y += struct.unpack(">h", self.data[p : p + 2])[0]
                    p += 2
                ys.append(y)
            contours = []
            start = 0
            for end in ends:
                contours.append([(xs[i], ys[i], bool(flags[i] & 1)) for i in range(start, end + 1)])
                start = end + 1
            self._cache[gid] = contours
            return contours
        else:
            contours = []
            while True:
                fl, cgid = struct.unpack(">HH", self.data[p : p + 4])
                p += 4
                if fl & 2:
                    if fl & 1:
                        dx, dy = struct.unpack(">hh", self.data[p : p + 4])
                        p += 4
                    else:
                        dx, dy = struct.unpack(">bb", self.data[p : p + 2])
                        p += 2
                else:
                    dx = dy = 0
                    p += 4 if (fl & 1) else 2
                a, b, c, d = 1.0, 0.0, 0.0, 1.0
                if fl & 8:
                    a = d = struct.unpack(">h", self.data[p : p + 2])[0] / 16384.0
                    p += 2
                elif fl & 64:
                    a, d = [v / 16384.0 for v in struct.unpack(">hh", self.data[p : p + 4])]
                    p += 4
                elif fl & 128:
                    a, b, c, d = [v / 16384.0 for v in struct.unpack(">hhhh", self.data[p : p + 8])]
                    p += 8
                for sub in self._glyph_contours(cgid):
                    contours.append([(a * x + c * y + dx, b * x + d * y + dy, on) for x, y, on in sub])
                if not (fl & 32):
                    break
            self._cache[gid] = contours
            return contours

    def text_to_path(self, text: str, size: float, x: float, y: float, fill: str) -> str:
        scale = size / self.upem
        cx = x
        cmds: list[str] = []

        def fmt(v: float) -> str:
            s = f"{v:.1f}".rstrip("0").rstrip(".")
            return "0" if s in ("-0", "") else s

        for ch in text:
            gid = self.cmap.get(ord(ch), 0)
            for contour in self._glyph_contours(gid):
                if not contour:
                    continue
                pts = [(cx + px * scale, y - py * scale, on) for px, py, on in contour]
                n = len(pts)
                if not pts[0][2]:
                    if pts[-1][2]:
                        pts = [pts[-1]] + pts[:-1]
                    else:
                        mx, my = (pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2
                        pts = [(mx, my, True)] + pts
                        n = len(pts)
                cmds.append(f"M{fmt(pts[0][0])} {fmt(pts[0][1])}")
                i = 1
                while i < n:
                    px, py, on = pts[i]
                    if on:
                        cmds.append(f"L{fmt(px)} {fmt(py)}")
                        i += 1
                    else:
                        nx, ny, non = pts[(i + 1) % n]
                        if non:
                            cmds.append(f"Q{fmt(px)} {fmt(py)} {fmt(nx)} {fmt(ny)}")
                            i += 2
                        else:
                            mx, my = (px + nx) / 2, (py + ny) / 2
                            cmds.append(f"Q{fmt(px)} {fmt(py)} {fmt(mx)} {fmt(my)}")
                            i += 1
                cmds.append("Z")
            cx += self.adv[gid] * scale
        return f'<path d="{"".join(cmds)}" fill="{fill}"/>' if cmds else ""


class FontEngine:
    """Automatic Chinese TrueType font loader (supports Bold and Regular)."""

    def __init__(self, bold_path: str | None = None, regular_path: str | None = None):
        windir = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        bold_candidates = [
            bold_path,
            windir / "msyhbd.ttc",
            windir / "simhei.ttf",
            "/System/Library/Fonts/PingFang.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        ]
        reg_candidates = [
            regular_path,
            windir / "msyh.ttc",
            windir / "simhei.ttf",
            "/System/Library/Fonts/PingFang.ttc",
            "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
        ]
        b_file = next((Path(p) for p in bold_candidates if p and Path(p).is_file()), None)
        r_file = next((Path(p) for p in reg_candidates if p and Path(p).is_file()), b_file)
        if not b_file:
            raise FileNotFoundError("未找到可用的中文字体（如 msyhbd.ttc / simhei.ttf）")
        self.bold_font = TrueTypeSVG(b_file)
        self.reg_font = TrueTypeSVG(r_file) if r_file else self.bold_font

    def text(self, text: str, size: float, x: float, y: float, fill: str, bold: bool = True) -> str:
        font = self.bold_font if bold else self.reg_font
        return font.text_to_path(text, size, x, y, fill)


# ─── SMIL 动画原语与常用物理反馈组件 ───

def smil_opacity(values: str, key_times: str, dur: str = DUR) -> str:
    return f'<animate attributeName="opacity" values="{values}" keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite"/>'


def smil_attr(
    attr: str,
    values: str,
    key_times: str,
    spline: str = "0.45 0 0.55 1",
    dur: str = DUR,
) -> str:
    """通用属性 SMIL 补间（支持 points/width/height/x/y/r/fill/stroke-dashoffset）。"""
    segs = len(key_times.split(";")) - 1
    splines = ";".join([spline] * segs)
    return (
        f'<animate attributeName="{attr}" values="{values}" keyTimes="{key_times}" '
        f'dur="{dur}" repeatCount="indefinite" calcMode="spline" keySplines="{splines}"/>'
    )


def smil_stroke_draw(
    length: float,
    t_start: float,
    t_end: float,
    dur: str = DUR,
    reverse: bool = False,
    spline: str = "0.23 1 0.32 1",
    erase_start: float | None = None,
    erase_end: float | None = None,
) -> str:
    """生成 stroke-dashoffset 描边生长动画，可选后半程反向擦除实现转场退场。"""
    v0 = 0 if reverse else length
    v1 = length if reverse else 0
    if erase_start is not None and erase_end is not None:
        v2 = -length if not reverse else length
        kt = f"0;{t_start:.3f};{t_end:.3f};{erase_start:.3f};{erase_end:.3f};1"
        vals = f"{v0:.1f};{v0:.1f};{v1:.1f};{v1:.1f};{v2:.1f};{v2:.1f}"
    else:
        kt = f"0;{t_start:.3f};{t_end:.3f};1"
        vals = f"{v0:.1f};{v0:.1f};{v1:.1f};{v1:.1f}"
    return smil_attr("stroke-dashoffset", vals, kt, spline=spline, dur=dur)


def smil_transform(
    kind: str,
    values: str,
    key_times: str,
    spline: str = "0.23 1 0.32 1",
    dur: str = DUR,
) -> str:
    segs = len(key_times.split(";")) - 1
    splines = ";".join([spline] * segs)
    return (
        f'<animateTransform attributeName="transform" type="{kind}" values="{values}" '
        f'keyTimes="{key_times}" dur="{dur}" repeatCount="indefinite" '
        f'calcMode="spline" keySplines="{splines}"/>'
    )


def scale_around(
    cx: float,
    cy: float,
    values: str,
    key_times: str,
    inner: str,
    spline: str = "0.23 1 0.32 1",
    dur: str = DUR,
) -> str:
    return (
        f'<g transform="translate({cx} {cy})"><g>'
        f'{smil_transform("scale", values, key_times, spline, dur=dur)}'
        f'<g transform="translate({-cx} {-cy})">{inner}</g></g></g>'
    )


def rotate_around(
    cx: float,
    cy: float,
    values: str,
    key_times: str,
    inner: str,
    spline: str = "0.23 1 0.32 1",
    dur: str = DUR,
) -> str:
    """围绕中心点 (cx, cy) 做旋转动画。"""
    return (
        f'<g transform="translate({cx} {cy})"><g>'
        f'{smil_transform("rotate", values, key_times, spline, dur=dur)}'
        f'<g transform="translate({-cx} {-cy})">{inner}</g></g></g>'
    )


def skew_around(
    axis: str,
    cx: float,
    cy: float,
    values: str,
    key_times: str,
    inner: str,
    spline: str = "0.23 1 0.32 1",
    dur: str = DUR,
) -> str:
    """围绕中心点 (cx, cy) 做 2.5D 轴测斜切动画（skewX / skewY）。"""
    return (
        f'<g transform="translate({cx} {cy})"><g>'
        f'{smil_transform(axis, values, key_times, spline, dur=dur)}'
        f'<g transform="translate({-cx} {-cy})">{inner}</g></g></g>'
    )


def perspective_grid(
    cx: float,
    y_horizon: float,
    y_bottom: float,
    top_w: float,
    bot_w: float,
    cols: int = 6,
    rows: int = 4,
    stroke: str = "#CBD5E1",
) -> str:
    """生成纯矢量 3D 透视地面网格（无 <defs>）。"""
    lines: list[str] = []
    for i in range(cols + 1):
        t = i / cols - 0.5
        x1 = cx + t * top_w
        x2 = cx + t * bot_w
        lines.append(f'<line x1="{x1:.1f}" y1="{y_horizon:.1f}" x2="{x2:.1f}" y2="{y_bottom:.1f}" stroke="{stroke}" stroke-width="1"/>')
    for j in range(rows + 1):
        p = (j / rows) ** 1.35
        y = y_horizon + p * (y_bottom - y_horizon)
        w = top_w + p * (bot_w - top_w)
        lines.append(f'<line x1="{cx - w / 2:.1f}" y1="{y:.1f}" x2="{cx + w / 2:.1f}" y2="{y:.1f}" stroke="{stroke}" stroke-width="1"/>')
    return "".join(lines)


def check_badge(cx: float, cy: float, r: float, t_appear: float, dur: str = DUR) -> str:
    t1 = f"{t_appear:.3f}"
    t2 = f"{t_appear + 0.025:.3f}"
    t3 = f"{t_appear + 0.045:.3f}"
    s = r / 11.0
    inner = (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#10B981" stroke="#FFFFFF" stroke-width="{2 * s:.1f}"/>'
        f'<path d="M{cx - 4.5 * s:.1f} {cy:.1f}l{3 * s:.1f} {3.2 * s:.1f}l{6.5 * s:.1f}-{6.5 * s:.1f}" '
        f'fill="none" stroke="#FFFFFF" stroke-width="{2.4 * s:.1f}" stroke-linecap="round" stroke-linejoin="round"/>'
    )
    return scale_around(cx, cy, "0;0;1.28;1;1", f"0;{t1};{t2};{t3};1", inner, dur=dur)


def launch_recoil(
    cx: float,
    cy: float,
    inner: str,
    t_shake: float = 0.68,
    t_recoil: float = 0.74,
    t_launch: float = 0.85,
    dx: float = 980.0,
    dy: float = 0.0,
    recoil_dx: float = -26.0,
    dur: str = DUR,
) -> str:
    """三段式物理发射：高频微震 -> 后坐挤压蓄力 -> 加速拉伸冲出（参考摸鱼小李火箭发射）。"""
    ts = [t_shake, t_shake + 0.01, t_shake + 0.02, t_shake + 0.03, t_shake + 0.04, t_recoil, t_launch]
    tr_vals = f"0 0;0 0;0 -1.6;0 1.6;0 -1.6;0 0;{recoil_dx:.1f} 0;{dx:.1f} {dy:.1f};{dx:.1f} {dy:.1f}"
    tr_kt = f"0;{ts[0]:.3f};{ts[1]:.3f};{ts[2]:.3f};{ts[3]:.3f};{ts[4]:.3f};{ts[5]:.3f};{ts[6]:.3f};1"
    tr_sp = "0.45 0 0.55 1;0 0 1 1;0 0 1 1;0 0 1 1;0 0 1 1;0.23 1 0.32 1;0.55 0 0.85 0.45;0.45 0 0.55 1"
    sc_vals = "1 1;1 1;.94 1.07;1.1 .93;1.1 .93"
    sc_kt = f"0;{ts[4]:.3f};{ts[5]:.3f};{ts[6]:.3f};1"
    return (
        f'<g><animateTransform attributeName="transform" type="translate" values="{tr_vals}" '
        f'keyTimes="{tr_kt}" dur="{dur}" repeatCount="indefinite" calcMode="spline" keySplines="{tr_sp}"/>'
        f'<g transform="translate({cx} {cy})"><g>'
        f'{smil_transform("scale", sc_vals, sc_kt, spline="0.23 1 0.32 1", dur=dur)}'
        f'<g transform="translate({-cx} {-cy})">{inner}</g></g></g></g>'
    )


def particle_fountain(
    ox: float,
    oy: float,
    particles: list[tuple[str, float, float, float]],
    t_start: float = 0.28,
    step: float = 0.015,
    span: float = 0.10,
    dur: str = DUR,
) -> str:
    """多段抛物线粒子喷泉：particles 每项为 (inner_svg, dx, dy_peak, dy_end)。"""
    out: list[str] = []
    for idx, (inner, dx, dy_peak, dy_end) in enumerate(particles):
        t0 = t_start + idx * step
        t1 = t0 + span * 0.5
        t2 = min(0.87, t0 + span)
        kt = f"0;{t0:.3f};{t1:.3f};{t2:.3f};1"
        vals = f"0 0;0 0;{dx * 0.55:.1f} {dy_peak:.1f};{dx:.1f} {dy_end:.1f};{dx:.1f} {dy_end:.1f}"
        op = smil_opacity("0;0;1;1;0;0", f"0;{t0:.3f};{t0 + 0.01:.3f};{max(t2, 0.84):.3f};0.88;1", dur=dur)
        out.append(
            f'<g transform="translate({ox} {oy})" opacity="0">{op}'
            f'<g>{smil_transform("translate", vals, kt, spline="0.23 1 0.32 1", dur=dur)}{inner}</g></g>'
        )
    return "".join(out)


def stagger_bounce(
    items: list[str],
    t_start: float = 0.62,
    step: float = 0.025,
    jump: float = -6.4,
    dur: str = DUR,
) -> str:
    """队列错峰波浪弹跳：适合多角色/多图标依次轻跳收尾。"""
    out: list[str] = []
    for idx, inner in enumerate(items):
        t0 = t_start + idx * step
        t1 = t0 + 0.024
        t2 = min(0.87, t0 + 0.05)
        kt = f"0;{t0:.3f};{t1:.3f};{t2:.3f};1"
        vals = f"0 0;0 0;0 {jump:.1f};0 0;0 0"
        out.append(f'<g>{smil_transform("translate", vals, kt, spline="0.23 1 0.32 1", dur=dur)}{inner}</g>')
    return "".join(out)


def ripple_pulse(
    cx: float,
    cy: float,
    r_start: float = 8.0,
    r_end: float = 34.0,
    t_hit: float = 0.40,
    span: float = 0.14,
    color: str = "#10B981",
    dur: str = DUR,
) -> str:
    """节点命中/落地瞬间的同心圆波纹扩散（animate:r + opacity）。"""
    t1 = min(0.88, t_hit + span)
    kt = f"0;{t_hit:.3f};{t1:.3f};1"
    r_anim = smil_attr("r", f"{r_start:.1f};{r_start:.1f};{r_end:.1f};{r_end:.1f}", kt, spline="0.23 1 0.32 1", dur=dur)
    op_anim = smil_opacity("0;0;.65;0;0", f"0;{max(0.0, t_hit - 0.005):.3f};{t_hit:.3f};{t1:.3f};1", dur=dur)
    return f'<circle cx="{cx}" cy="{cy}" r="{r_start:.1f}" fill="none" stroke="{color}" stroke-width="2" opacity="0">{r_anim}{op_anim}</circle>'


def smil_motion(
    path_d: str,
    inner: str,
    t_start: float = 0.28,
    t_end: float = 0.56,
    rotate: str = "auto",
    dur: str = DUR,
) -> str:
    """沿任意 SVG 贝塞尔路径做 <animateMotion> 轨迹运动（保持循环同步）。"""
    kt = f"0;{t_start:.3f};{t_end:.3f};1"
    kp = "0;0;1;1"
    sp = "0.45 0 0.55 1;0.23 1 0.32 1;0.45 0 0.55 1"
    op = smil_opacity("0;0;1;1;0;0", f"0;{t_start:.3f};{t_start + 0.015:.3f};{t_end:.3f};{min(0.90, t_end + 0.02):.3f};1", dur=dur)
    return (
        f'<g opacity="0">{op}'
        f'<animateMotion path="{path_d}" keyPoints="{kp}" keyTimes="{kt}" '
        f'dur="{dur}" repeatCount="indefinite" calcMode="spline" keySplines="{sp}" rotate="{rotate}"/>'
        f'{inner}</g>'
    )


def load_brand_opener(dur: str = DUR) -> str:
    """加载预烘焙的「像素梦哥 + 16 组点阵字坍缩粒子」固定母版片段，支持同步主周期 dur。"""
    frag = OPENER_ASSET.read_text(encoding="utf-8")
    if dur != DUR:
        frag = frag.replace(f'dur="{DUR}"', f'dur="{dur}"')
    return frag


def wrap_stage(stage_inner: str, dur: str = DUR) -> str:
    """包一层主舞台 0.22 淡入、0.88 淡出控制器。"""
    return (
        f'<g opacity="0">'
        f'{smil_opacity("0;0;1;1;0;0", "0;.22;.26;.88;.91;1", dur=dur)}'
        f"{stage_inner}</g>"
    )


def assemble_svg(stage_svg: str, aria_label: str, dur: str = DUR) -> str:
    """将主舞台与品牌开场母版组装为完整的 1246×220 纯 SVG+SMIL 源码。"""
    opener = load_brand_opener(dur=dur)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
        f'preserveAspectRatio="xMidYMid meet" role="img" aria-label="{escape_xml(aria_label)}" '
        f'style="display:block;width:100%;height:auto;max-width:{W}px;margin:0 auto;background:transparent;">'
        f"{stage_svg}{opener}</svg>"
    )


def validate_svg_compliance(svg: str) -> list[str]:
    """检查 SVG 是否满足微信公众号内嵌 SMIL 规范（零 text/image/script/defs/foreignObject，含缓动与双周期）。"""
    errors: list[str] = []
    for forbidden in ("text", "image", "script", "foreignObject", "defs", "style"):
        if re.search(rf"<{forbidden}\b", svg, re.I):
            errors.append(f"包含禁止的标签 <{forbidden}>")
    if 'viewBox="0 0 1246 220"' not in svg:
        errors.append('缺少标准 viewBox="0 0 1246 220"')
    if len(re.findall(r"<animate\b", svg)) < 30:
        errors.append("<animate> 数量过少（需包含点阵坍缩与场景显隐）")
    if len(re.findall(r"<animateTransform\b", svg)) < 30:
        errors.append("<animateTransform> 数量过少")
    if 'calcMode="spline"' not in svg:
        errors.append('缺少 calcMode="spline" 缓动曲线')
    return errors


def build_preview_html(svg: str, title: str, stops: list[tuple[float, str]] | None = None) -> str:
    """生成带「一键复制公众号富文本片头」与多时间点定格检视的独立 HTML 预览页。"""
    if not stops:
        stops = [
            (0.5, "品牌口号"),
            (1.55, "粒子坍缩"),
            (2.9, "第一幕"),
            (4.5, "第二幕"),
            (6.5, "收尾打勾"),
        ]
    btns = "\n      ".join(
        f'<button class="sec" onclick="seek({t})">定格 {t}s ({escape_xml(label)})</button>'
        for t, label in stops
    )
    return f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<title>{escape_xml(title)} · SVG 片头预览</title>
<style>
  body {{ font-family: -apple-system, "Microsoft YaHei", sans-serif; background: #f4f6f9; margin: 0; padding: 28px; color: #1e293b; }}
  .wrap {{ max-width: 1280px; margin: 0 auto; }}
  h1 {{ font-size: 20px; margin: 0 0 8px; }}
  p.sub {{ margin: 0 0 18px; color: #64748b; font-size: 14px; }}
  .card {{ background: #fff; border-radius: 14px; padding: 22px; box-shadow: 0 4px 16px rgba(15,23,42,.06); margin-bottom: 20px; }}
  .toolbar {{ display: flex; gap: 10px; align-items: center; margin-bottom: 14px; flex-wrap: wrap; }}
  button {{ background: #1e6fff; color: #fff; border: none; border-radius: 8px; padding: 8px 16px; font-size: 13.5px; font-weight: 600; cursor: pointer; }}
  button.sec {{ background: #e2e8f0; color: #1e293b; }}
  button:hover {{ opacity: .92; }}
  .status {{ font-size: 13px; color: #10b981; font-weight: 600; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>{escape_xml(title)}</h1>
  <p class="sub">1246×220 · 8s 循环 · 纯内嵌 SVG + SMIL（零 &lt;text&gt;、零 &lt;image&gt;、零 &lt;script&gt;、零 &lt;defs&gt;）</p>
  <div class="card">
    <div class="toolbar">
      <button onclick="copyWechat()">一键复制片头（可直接 Ctrl+V 粘贴到公众号后台）</button>
      <button class="sec" onclick="seek(null)">正常循环播放</button>
      {btns}
      <span id="msg" class="status"></span>
    </div>
    <div id="wechat-clip" style="background:#ffffff;padding:4px 0;">{svg}</div>
  </div>
</div>
<script>
function seek(t) {{
  const s = document.querySelector('#wechat-clip svg');
  if (t === null) {{ s.unpauseAnimations(); document.getElementById('msg').textContent = '已恢复循环播放'; }}
  else {{ s.pauseAnimations(); s.setCurrentTime(t); document.getElementById('msg').textContent = '已定格在 ' + t + 's'; }}
}}
function copyWechat() {{
  const s = document.querySelector('#wechat-clip svg');
  s.unpauseAnimations();
  const node = document.getElementById('wechat-clip');
  const range = document.createRange();
  range.selectNodeContents(node);
  const sel = window.getSelection();
  sel.removeAllRanges();
  sel.addRange(range);
  document.execCommand('copy');
  sel.removeAllRanges();
  document.getElementById('msg').textContent = '已复制富文本片头！去公众号草稿正文直接 Ctrl+V 即可';
}}
</script>
</body>
</html>"""


def save_intro_bundle(
    svg: str,
    out_svg: str | Path,
    out_preview: str | Path | None = None,
    title: str = "程序员梦哥 · 公众号 SVG 片头",
    stops: list[tuple[float, str]] | None = None,
) -> dict[str, str | int]:
    """校验并落盘 intro.svg 与 preview.html。"""
    errors = validate_svg_compliance(svg)
    if errors:
        raise ValueError("SVG 片头合规检查未通过：" + "；".join(errors))
    svg_path = Path(out_svg).resolve()
    svg_path.parent.mkdir(parents=True, exist_ok=True)
    svg_path.write_text(svg, encoding="utf-8")
    result: dict[str, str | int] = {
        "svg": str(svg_path),
        "bytes": len(svg.encode("utf-8")),
        "animate": len(re.findall(r"<animate\b", svg)),
        "animateTransform": len(re.findall(r"<animateTransform\b", svg)),
    }
    if out_preview:
        prev_path = Path(out_preview).resolve()
        prev_path.parent.mkdir(parents=True, exist_ok=True)
        prev_path.write_text(build_preview_html(svg, title, stops), encoding="utf-8")
        result["preview"] = str(prev_path)
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--validate", required=True, help="待校验的 .svg 文件路径")
    parser.add_argument("--out-preview", help="可选：输出的交互预览 .html 文件路径")
    parser.add_argument("--title", default="程序员梦哥 · 公众号 SVG 片头", help="预览页标题")
    args = parser.parse_args(argv)

    svg_path = Path(args.validate).resolve()
    svg = svg_path.read_text(encoding="utf-8")
    errors = validate_svg_compliance(svg)
    result = {
        "svg": str(svg_path),
        "valid": len(errors) == 0,
        "errors": errors,
        "bytes": len(svg.encode("utf-8")),
        "animate": len(re.findall(r"<animate\b", svg)),
        "animateTransform": len(re.findall(r"<animateTransform\b", svg)),
    }
    if args.out_preview and not errors:
        prev_path = Path(args.out_preview).resolve()
        prev_path.parent.mkdir(parents=True, exist_ok=True)
        prev_path.write_text(build_preview_html(svg, args.title), encoding="utf-8")
        result["preview"] = str(prev_path)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    raise SystemExit(main())
