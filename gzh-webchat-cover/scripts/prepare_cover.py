"""Post-process generated WeChat Official Account covers.

Center-crops and resizes a generated image to standard 900x383 (2.35:1),
exports a 383x383 (1:1) center-crop preview for safety checking, and
optionally adds a 3px sky-blue bottom hairline when --bottom-bar is passed.
"""
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Tuple

from PIL import Image, ImageDraw

COVER_WIDTH = 900
COVER_HEIGHT = 383
BOTTOM_BAR_HEIGHT = 3
BOTTOM_BAR_COLOR = (56, 189, 248)  # #38BDF8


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

    return im.resize((width, height), Image.Resampling.LANCZOS).convert("RGB")


def prepare_cover(
    input_path: Path,
    output_path: Path,
    bottom_bar: bool = False,
    export_square_preview: bool = True,
) -> Tuple[Path, Path | None]:
    """Crop/resize cover to 900x383 and optionally export 1:1 center-crop preview."""
    with Image.open(input_path) as raw:
        cover = fit_cover(raw, COVER_WIDTH, COVER_HEIGHT)

    if bottom_bar:
        draw = ImageDraw.Draw(cover)
        draw.rectangle([0, COVER_HEIGHT - BOTTOM_BAR_HEIGHT, COVER_WIDTH, COVER_HEIGHT], fill=BOTTOM_BAR_COLOR)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    cover.save(output_path)

    preview_path: Path | None = None
    if export_square_preview:
        preview_path = output_path.with_name(f"{output_path.stem}_1x1_preview{output_path.suffix}")
        sq_left = (COVER_WIDTH - COVER_HEIGHT) // 2
        square = cover.crop((sq_left, 0, sq_left + COVER_HEIGHT, COVER_HEIGHT))
        square.save(preview_path)

    return output_path, preview_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Standardize WeChat cover to 900x383 and export 1:1 preview.")
    parser.add_argument("--input", required=True, help="Path to generated cover image")
    parser.add_argument("--output", required=True, help="Path to final 900x383 cover image")
    parser.add_argument("--bottom-bar", action="store_true", help="Optionally add a 3px sky-blue bottom hairline")
    parser.add_argument("--no-preview", action="store_true", help="Skip 1:1 center-crop preview export")
    args = parser.parse_args()

    out_path, preview_path = prepare_cover(
        input_path=Path(args.input),
        output_path=Path(args.output),
        bottom_bar=args.bottom_bar,
        export_square_preview=not args.no_preview,
    )
    print(f"Saved cover: {out_path}")
    if preview_path:
        print(f"Saved 1:1 preview: {preview_path}")


if __name__ == "__main__":
    main()
