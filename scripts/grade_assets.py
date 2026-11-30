"""Grade raw photos into the Vox silver-gelatin look and matte cutouts.

Usage:
    python3 scripts/grade_assets.py bg  <in> <out.jpg> [--size 1080x1920] [--contrast 1.14] [--brightness 0.74]
    python3 scripts/grade_assets.py cut <in> <out.png> [--contrast 1.12] [--key-threshold 40]

bg  : monochrome, cover-cropped plate for dark stages / Mode A squares (use --size 1080x1080).
cut : foreground cutout. Uses the input's alpha if present, otherwise keys out a #00FF00
      chroma background; despills, grades to monochrome, trims to content, and verifies
      all four corners are fully transparent.
"""
import argparse
import sys

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter, ImageOps


def grade(gray: Image.Image, contrast: float, brightness: float) -> Image.Image:
    gray = ImageEnhance.Contrast(gray).enhance(contrast)
    return ImageEnhance.Brightness(gray).enhance(brightness)


def make_bg(src: str, out: str, size: str, contrast: float, brightness: float):
    w, h = map(int, size.lower().split("x"))
    img = ImageOps.exif_transpose(Image.open(src)).convert("L")
    img = ImageOps.fit(img, (w, h), Image.LANCZOS, centering=(0.5, 0.45))
    grade(img, contrast, brightness).convert("RGB").save(out, quality=90)
    print(f"Saved {out} ({w}x{h})")


def chroma_alpha(rgb: np.ndarray, threshold: int) -> np.ndarray:
    r, g, b = (rgb[..., i].astype(np.int16) for i in range(3))
    greenness = g - np.maximum(r, b)
    alpha = np.clip(255 - (greenness - threshold // 2) * (255 / max(threshold, 1)), 0, 255)
    return alpha.astype(np.uint8)


def make_cut(src: str, out: str, contrast: float, threshold: int):
    img = ImageOps.exif_transpose(Image.open(src))
    if img.mode in ("RGBA", "LA") and img.getchannel("A").getextrema()[0] < 255:
        rgba = np.array(img.convert("RGBA"))
        alpha = rgba[..., 3]
    else:
        rgba = np.array(img.convert("RGBA"))
        alpha = chroma_alpha(rgba[..., :3], threshold)
        rgba[..., 1] = np.minimum(rgba[..., 1], np.maximum(rgba[..., 0], rgba[..., 2]))
    alpha_img = Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(0.8))
    gray = grade(Image.fromarray(rgba[..., :3]).convert("L"), contrast, 1.0)
    result = Image.merge("LA", (gray, alpha_img)).convert("RGBA")
    bbox = alpha_img.point(lambda v: 255 if v > 8 else 0).getbbox()
    if not bbox:
        sys.exit("Cutout is empty: key threshold too aggressive or wrong background colour.")
    pad = 12
    l, t, r, b = bbox
    result = result.crop((max(l - pad, 0), max(t - pad, 0), min(r + pad, result.width), min(b + pad, result.height)))
    a = np.array(result.getchannel("A"))
    corners = [int(a[0, 0]), int(a[0, -1]), int(a[-1, 0]), int(a[-1, -1])]
    result.save(out)
    status = "OK" if corners == [0, 0, 0, 0] else "WARN: subject touches the frame edge or background not fully keyed"
    print(f"Saved {out} {result.size} corners={corners} {status}")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("bg")
    b.add_argument("src")
    b.add_argument("out")
    b.add_argument("--size", default="1080x1920")
    b.add_argument("--contrast", type=float, default=1.14)
    b.add_argument("--brightness", type=float, default=0.74)
    c = sub.add_parser("cut")
    c.add_argument("src")
    c.add_argument("out")
    c.add_argument("--contrast", type=float, default=1.12)
    c.add_argument("--key-threshold", type=int, default=40)
    a = ap.parse_args()
    if a.cmd == "bg":
        make_bg(a.src, a.out, a.size, a.contrast, a.brightness)
    else:
        make_cut(a.src, a.out, a.contrast, a.key_threshold)


if __name__ == "__main__":
    main()
