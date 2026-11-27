"""Audit exact global GSAP timestamps (scene_start + local_tl_time) across a HyperFrames project.

Usage:
    python3 scripts/audit_sfx_cues.py <project_root>

Outputs:
    - Per-scene table of kinetic title pop-ins, hard scene cuts, and special reveals
    - Ready-to-paste Python lists (TITLE_POP_TIMES, SCENE_CUT_TIMES) for add_sfx_template.py
"""
import re
import sys
from pathlib import Path


def audit_project(project_root: Path):
    idx_path = project_root / "index.html"
    if not idx_path.exists():
        raise SystemExit(f"index.html not found in {project_root}")

    idx = idx_path.read_text(encoding="utf-8")
    scenes = re.findall(
        r'data-composition-id="(s\d+_\w+)".*?data-start="([0-9.]+)".*?data-duration="([0-9.]+)"',
        idx,
    )

    title_pops = []
    scene_cuts = []

    for i, (sid, start_s, dur_s) in enumerate(scenes):
        st = float(start_s)
        du = float(dur_s)
        if i > 0:
            # Place transition whoosh 0.18s before scene cut so crest crosses the edit
            scene_cuts.append((round(st - 0.18, 2), f"cut -> {sid} ({st:.2f}s)"))

        comp_path = project_root / "compositions" / f"{sid}.html"
        if not comp_path.exists():
            continue
        html = comp_path.read_text(encoding="utf-8")
        print(f"\n=== {sid} [{st:.2f}s .. {st + du:.2f}s, dur={du:.2f}s] ===")

        for line in html.splitlines():
            m = re.search(
                r'tl\.(fromTo|to|set)\(\s*["\']([^"\']+)["\'](.*),\s*([0-9.]+)\s*\);',
                line,
            )
            if not m:
                continue
            method, target, body, lt = m.group(1), m.group(2), m.group(3), float(m.group(4))
            gt = round(st + lt, 2)

            # Detect kinetic title rack-focus pop-ins: opacity: 0 -> opacity: 1 with blur(8..14px)
            is_title_pop = (
                method == "fromTo"
                and "opacity: 0" in body
                and ("blur(10px)" in body or "blur(12px)" in body or "blur(14px)" in body or "blur(8px)" in body)
                and not any(skip in target for skip in ("-stage", "-bg", "-a\"", "-wash"))
            )
            if is_title_pop:
                title_pops.append((gt, f"{sid} {target}"))
                print(f"  [TITLE POP]  local={lt:5.2f}s  GLOBAL={gt:6.2f}s  {target}")
            elif method == "set" and "opacity: 1" in body and "-bg" not in target:
                print(f"  [BEAT CUT ]  local={lt:5.2f}s  GLOBAL={gt:6.2f}s  {target}")
            elif "strokeDashoffset: 0" in body or "scaleX: 1" in body:
                print(f"  [GRAPHIC  ]  local={lt:5.2f}s  GLOBAL={gt:6.2f}s  {target}")

    print("\n# --- Copy into add_sfx script ---")
    print("TITLE_POP_TIMES = [")
    for t, label in title_pops:
        print(f"    {t:6.2f},  # {label}")
    print("]")
    print("\nWHOOSH_TIMES = [")
    for t, label in scene_cuts:
        print(f"    {t:6.2f},  # {label}")
    print("]")


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
    audit_project(root.resolve())
