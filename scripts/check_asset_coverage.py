#!/usr/bin/env -S uv run --with json5
"""Gate: every scene must carry real photographic media, not just SVG line art and text.

Usage:
    scripts/check_asset_coverage.py <project_root>

A pure data-chart scene may opt out with `data-asset-exempt="chart"` on its root element,
but at most 20% of scenes. Exit code 1 if any non-exempt scene has no photo/cutout/footage
layer, too many scenes are exempt, or a referenced media file does not exist.
"""
import re
import sys
from pathlib import Path

from vox_common import CONFIG, active_scene_config, asset_paths, read_config

MEDIA_EXT = {".jpg", ".jpeg", ".png", ".webp", ".mp4", ".mov", ".webm"}
TEXTURE_PREFIXES = ("grain_", "fx_", "tex_")
NON_SCENES = {"grain_overlay", "transitions", "captions", "cover"}
MAX_EXEMPT_SHARE = 0.20


def scene_media(html: str) -> list[str]:
    srcs = re.findall(r'<(?:img|video|source)\b[^>]*\bsrc="([^"]+)"', html)
    srcs += re.findall(r'url\(["\']?([^"\')]+)["\']?\)', html)
    if CONFIG.search(html):
        config = active_scene_config(read_config(html))
        srcs.extend(asset_paths(config))
    return sorted({src for src in srcs if Path(src).suffix.lower() in MEDIA_EXT})


def main(root: Path) -> int:
    comps = sorted((root / "compositions").glob("*.html"))
    if not comps:
        sys.exit(f"No compositions found in {root / 'compositions'}")
    failures = 0
    scenes = exempt = 0
    print(f"{'scene':28} {'photo/footage':>13} {'svg':>4}  status")
    for comp in comps:
        if comp.stem in NON_SCENES:
            continue
        html = comp.read_text(encoding="utf-8")
        scenes += 1
        is_exempt = "data-asset-exempt=" in html
        exempt += is_exempt
        media = scene_media(html)
        real = [m for m in media if not Path(m).name.startswith(TEXTURE_PREFIXES)]
        missing = [m for m in media if not (root / m).exists()]
        svg_count = len(re.findall(r"<svg\b", html))
        problems = []
        if not real and not is_exempt:
            problems.append("NO PHOTO/FOOTAGE")
        if missing:
            problems.append("missing: " + ", ".join(missing))
        failures += bool(problems)
        print(f"{comp.stem:28} {len(real):>13} {svg_count:>4}  {'; '.join(problems) or ('exempt (chart)' if is_exempt and not real else 'ok')}")
    if exempt > MAX_EXEMPT_SHARE * scenes:
        failures += 1
        print(f"\nToo many exempt scenes: {exempt}/{scenes} (max {MAX_EXEMPT_SHARE:.0%}).")
    print(f"\n{failures} problem(s)." if failures else "\nAll scenes carry real media.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()))
