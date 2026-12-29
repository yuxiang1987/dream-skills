"""Convert a generated retro pixel-window illustration into a true transparent-background PNG.

Flood-fills only from the 4 outer edges so exterior white/near-white background becomes
fully transparent (alpha=0) while interior pure-white cards inside the closed window
border remain 100% opaque, then tightly crops to the window bounding box.
"""
from __future__ import annotations

import argparse
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image


def make_window_transparent(
    src_path: str | Path,
    dst_path: str | Path,
    *,
    white_threshold: int = 238,
    max_chroma: int = 14,
    pad: int = 0,
) -> tuple[int, int]:
    """Remove exterior white background and save a tightly cropped RGBA PNG."""
    im = Image.open(src_path).convert("RGBA")
    arr = np.array(im)
    h, w, _ = arr.shape

    r = arr[:, :, 0].astype(np.int16)
    g = arr[:, :, 1].astype(np.int16)
    b = arr[:, :, 2].astype(np.int16)
    chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    is_bg = (r >= white_threshold) & (g >= white_threshold) & (b >= white_threshold) & (chroma <= max_chroma)

    visited = np.zeros((h, w), dtype=bool)
    queue: deque[tuple[int, int]] = deque()

    for x in range(w):
        if is_bg[0, x] and not visited[0, x]:
            visited[0, x] = True
            queue.append((0, x))
        if is_bg[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            queue.append((h - 1, x))
    for y in range(h):
        if is_bg[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            queue.append((y, 0))
        if is_bg[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            queue.append((y, w - 1))

    while queue:
        cy, cx = queue.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True
                queue.append((ny, nx))

    arr[visited, 3] = 0
    arr[visited, :3] = 0

    opaque = arr[:, :, 3] > 0
    ys, xs = np.where(opaque)
    if len(xs) == 0:
        raise ValueError(f"No opaque foreground found in {src_path}")

    y0, y1 = int(ys.min()), int(ys.max()) + 1
    x0, x1 = int(xs.min()), int(xs.max()) + 1
    cropped = arr[y0:y1, x0:x1]

    if pad > 0:
        ch, cw, _ = cropped.shape
        padded = np.zeros((ch + pad * 2, cw + pad * 2, 4), dtype=np.uint8)
        padded[pad : pad + ch, pad : pad + cw] = cropped
        cropped = padded

    out_im = Image.fromarray(cropped, mode="RGBA")
    dst = Path(dst_path)
    dst.parent.mkdir(parents=True, exist_ok=True)
    out_im.save(dst, format="PNG")
    return out_im.size


def main() -> None:
    parser = argparse.ArgumentParser(description="Strip exterior white background to transparent RGBA PNG.")
    parser.add_argument("src", help="Input image path (JPG/PNG)")
    parser.add_argument("dst", help="Output transparent PNG path")
    parser.add_argument("--white-threshold", type=int, default=238, help="Min RGB channel for exterior white (default 238)")
    parser.add_argument("--max-chroma", type=int, default=14, help="Max RGB channel spread for exterior neutral white (default 14)")
    parser.add_argument("--pad", type=int, default=0, help="Optional transparent padding pixels around tight crop (default 0)")
    args = parser.parse_args()

    size = make_window_transparent(
        args.src,
        args.dst,
        white_threshold=args.white_threshold,
        max_chroma=args.max_chroma,
        pad=args.pad,
    )
    print(f"OK: {args.dst} (RGBA {size[0]}x{size[1]})")


if __name__ == "__main__":
    main()
