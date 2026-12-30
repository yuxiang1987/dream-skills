"""Post-process generated WeChat Official Account covers.

Resizes/crops a generated image to standard 900x383 (2.35:1), stamps a crisp
4x-supersampled circular sky-blue "梦哥" seal in the top-right corner with
automatic light/dark backdrop contrast adaptation, optionally adds a 3px
sky-blue bottom hairline, and exports a 383x383 (1:1) center-crop preview.
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Iterable, Tuple

from PIL import Image, ImageDraw, ImageFont

COVER_WIDTH = 900
COVER_HEIGHT = 383
DEFAULT_STAMP_TEXT = "梦哥"
DEFAULT_STAMP_SIZE = 88
DEFAULT_STAMP_ANGLE = -12.0
DEFAULT_STAMP_MARGIN = 14
BOTTOM_BAR_HEIGHT = 3

FONT_CANDIDATES: Tuple[str, ...] = (
    r"C:\Windows\Fonts\msyhbd.ttc",
    r"C:\Windows\Fonts\simhei.ttf",
    r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
    r"C:\Windows\Fonts\msyh.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti Medium.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/usr/share/fonts/truetype/noto/NotoSansCJK-Bold.ttc",
)


def load_chinese_font(size: int, candidates: Iterable[str] = FONT_CANDIDATES) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for font_path in candidates:
        path = Path(font_path)
        if path.is_file():
            try:
                return ImageFont.truetype(str(path), size=size)
            except OSError:
                continue
    return ImageFont.load_default()


def fit_cover(im: Image.Image, width: int = COVER_WIDTH, height: int = COVER_HEIGHT) -> Image.Image:
    """Center-crop and resize an image to exact target aspect ratio."""
    src_w, src_h = im.size
    target_ratio = width / height
    src_ratio = src_w / src_h

    if abs(src_ratio - target_ratio) > 1e-3:
        if src_ratio > target_ratio:
            new_w = max(1, int(round(src_h * target_ratio)))
            left = (src_w - new_w) // 2
            im = im.crop((left, 0, left + new_w, src_h))
        else:
            new_h = max(1, int(round(src_w / target_ratio)))
            top = (src_h - new_h) // 2
            im = im.crop((0, top, src_w, top + new_h))

    return im.resize((width, height), Image.Resampling.LANCZOS).convert("RGBA")


def sample_region_luminance(im: Image.Image, box: Tuple[int, int, int, int]) -> float:
    """Return average perceived luminance (0..255) of a region."""
    crop = im.crop(box).convert("RGB")
    getter = getattr(crop, "get_flattened_data", crop.getdata)
    pixels = list(getter())
    if not pixels:
        return 128.0
    total = sum(0.299 * r + 0.587 * g + 0.114 * b for r, g, b in pixels)
    return total / len(pixels)


def _draw_five_point_star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r_outer: float, r_inner: float, fill: Tuple[int, int, int, int]) -> None:
    points = []
    for i in range(10):
        angle = math.radians(-90 + i * 36)
        r = r_outer if i % 2 == 0 else r_inner
        points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    draw.polygon(points, fill=fill)


def render_circular_stamp(
    text: str = DEFAULT_STAMP_TEXT,
    size: int = DEFAULT_STAMP_SIZE,
    dark_backdrop: bool = True,
    angle: float = DEFAULT_STAMP_ANGLE,
) -> Image.Image:
    """Render a 4x-supersampled circular sky-blue stamp with crisp anti-aliasing."""
    scale = 4
    canvas_size = size * scale
    stamp = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(stamp)

    if dark_backdrop:
        # Bright sky-blue ink with translucent deep-navy inner tint for dark scenes
        ink = (56, 189, 248, 242)        # #38BDF8
        inner_ink = (125, 211, 252, 225) # #7DD3FC
        fill_bg = (15, 23, 42, 165)      # subtle dark backing for busy scenes
        star_color = (250, 204, 21, 240) # warm star yellow accent
    else:
        # Rich royal-sky blue ink with translucent crisp white backing for bright/yellow scenes
        ink = (2, 132, 199, 245)         # #0284C7
        inner_ink = (37, 99, 235, 225)   # #2563EB
        fill_bg = (255, 255, 255, 195)   # clean white backing
        star_color = (245, 158, 11, 240) # amber star accent

    pad = int(round(canvas_size * 0.06))
    outer_box = [pad, pad, canvas_size - pad, canvas_size - pad]
    outer_width = max(4, int(round(canvas_size * 0.045)))

    # Translucent disc fill for reliable legibility over any texture
    draw.ellipse(outer_box, fill=fill_bg)
    # Outer bold ring
    draw.ellipse(outer_box, outline=ink, width=outer_width)

    # Inner thin ring
    inner_pad = pad + int(round(canvas_size * 0.085))
    inner_box = [inner_pad, inner_pad, canvas_size - inner_pad, canvas_size - inner_pad]
    inner_width = max(2, int(round(canvas_size * 0.018)))
    draw.ellipse(inner_box, outline=inner_ink, width=inner_width)

    # Top tiny star and bottom decorative dot inside the ring
    cx = canvas_size / 2
    cy = canvas_size / 2
    r_inner_ring = (canvas_size - 2 * inner_pad) / 2
    _draw_five_point_star(
        draw,
        cx=cx,
        cy=cy - r_inner_ring * 0.62,
        r_outer=canvas_size * 0.052,
        r_inner=canvas_size * 0.024,
        fill=star_color,
    )
    dot_r = max(3, int(round(canvas_size * 0.016)))
    dot_y = int(round(cy + r_inner_ring * 0.66))
    for dx in (-int(round(canvas_size * 0.07)), 0, int(round(canvas_size * 0.07))):
        draw.ellipse([cx + dx - dot_r, dot_y - dot_r, cx + dx + dot_r, dot_y + dot_r], fill=inner_ink)

    # Centered bold Chinese text ("梦哥")
    font_size = int(round(canvas_size * (0.28 if len(text) <= 2 else 0.21)))
    font = load_chinese_font(font_size)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = (canvas_size - tw) / 2 - bbox[0]
    ty = (canvas_size - th) / 2 - bbox[1] + canvas_size * 0.02
    draw.text((tx, ty), text, font=font, fill=ink)

    # Slight stamp rotation & smooth downscale
    rotated = stamp.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    final_w = max(1, int(round(rotated.width / scale)))
    final_h = max(1, int(round(rotated.height / scale)))
    return rotated.resize((final_w, final_h), Image.Resampling.LANCZOS)


def process_cover(
    input_path: Path,
    output_path: Path,
    stamp_text: str = DEFAULT_STAMP_TEXT,
    stamp_size: int = DEFAULT_STAMP_SIZE,
    angle: float = DEFAULT_STAMP_ANGLE,
    margin: int = DEFAULT_STAMP_MARGIN,
    bottom_bar: bool = True,
    export_square_preview: bool = True,
) -> Tuple[Path, Path | None]:
    """Process one cover image and optionally export its 1:1 center-crop preview."""
    with Image.open(input_path) as raw:
        canvas = fit_cover(raw, COVER_WIDTH, COVER_HEIGHT)

    # Sample top-right corner luminance to choose high-contrast sky-blue palette
    sample_x0 = max(0, COVER_WIDTH - stamp_size - margin * 2)
    sample_y1 = min(COVER_HEIGHT, stamp_size + margin * 2)
    lum = sample_region_luminance(canvas, (sample_x0, 0, COVER_WIDTH, sample_y1))
    dark_backdrop = lum < 140.0

    stamp = render_circular_stamp(
        text=stamp_text,
        size=stamp_size,
        dark_backdrop=dark_backdrop,
        angle=angle,
    )
    paste_x = max(0, COVER_WIDTH - stamp.width - margin)
    paste_y = max(0, margin)
    canvas.alpha_composite(stamp, dest=(paste_x, paste_y))

    if bottom_bar:
        bar_color = (56, 189, 248, 255) if dark_backdrop else (2, 132, 199, 255)
        draw = ImageDraw.Draw(canvas)
        draw.rectangle([0, COVER_HEIGHT - BOTTOM_BAR_HEIGHT, COVER_WIDTH, COVER_HEIGHT], fill=bar_color)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    final_rgb = canvas.convert("RGB")
    final_rgb.save(output_path)

    preview_path: Path | None = None
    if export_square_preview:
        preview_path = output_path.with_name(f"{output_path.stem}_1x1_preview{output_path.suffix}")
        sq_left = (COVER_WIDTH - COVER_HEIGHT) // 2
        square = final_rgb.crop((sq_left, 0, sq_left + COVER_HEIGHT, COVER_HEIGHT))
        square.save(preview_path)

    return output_path, preview_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Stamp circular sky-blue Mengge seal on WeChat cover.")
    parser.add_argument("--input", required=True, help="Path to generated cover image")
    parser.add_argument("--output", required=True, help="Path to final 900x383 cover image")
    parser.add_argument("--text", default=DEFAULT_STAMP_TEXT, help="Text inside circular stamp (default: 梦哥)")
    parser.add_argument("--stamp-size", type=int, default=DEFAULT_STAMP_SIZE, help="Diameter of stamp before rotation")
    parser.add_argument("--angle", type=float, default=DEFAULT_STAMP_ANGLE, help="Stamp rotation angle in degrees")
    parser.add_argument("--margin", type=int, default=DEFAULT_STAMP_MARGIN, help="Top-right margin in pixels")
    parser.add_argument("--no-bottom-bar", action="store_true", help="Disable 3px sky-blue bottom hairline")
    parser.add_argument("--no-preview", action="store_true", help="Skip 1:1 center-crop preview export")
    args = parser.parse_args()

    out_path, preview_path = process_cover(
        input_path=Path(args.input),
        output_path=Path(args.output),
        stamp_text=args.text,
        stamp_size=args.stamp_size,
        angle=args.angle,
        margin=args.margin,
        bottom_bar=not args.no_bottom_bar,
        export_square_preview=not args.no_preview,
    )
    print(f"Saved cover: {out_path}")
    if preview_path:
        print(f"Saved 1:1 preview: {preview_path}")


if __name__ == "__main__":
    main()
