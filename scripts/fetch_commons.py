"""Search and download public-domain / CC archival media from Wikimedia Commons.

Usage:
    python3 scripts/fetch_commons.py search "<1-2 keywords>" [--type image|video] [--limit 12]
    python3 scripts/fetch_commons.py get "File:<title>" <out_path> [--width 2000]

`search` prints candidates with size, license and URL (video URLs go straight into the
ffmpeg B-roll command in SKILL.md). `get` downloads an image and appends its credit to
credits.json in the output folder.
"""
import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://commons.wikimedia.org/w/api.php"
UA = "VoxCollageSkill/1.0 (archival documentary research)"
FILETYPE = {"image": "filetype:bitmap", "video": "filetype:video"}


def http_get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("unreachable")


def api(params: dict) -> dict:
    params = {**params, "format": "json", "formatversion": "2"}
    return json.loads(http_get(f"{API}?{urllib.parse.urlencode(params)}"))


def strip_html(s: str) -> str:

    return re.sub(r"<[^>]+>", "", s or "").strip()


def info(page: dict) -> dict:
    ii = page["imageinfo"][0]
    meta = ii.get("extmetadata", {})
    return {
        "title": page["title"],
        "width": ii.get("width"),
        "height": ii.get("height"),
        "mime": ii.get("mime"),
        "license": meta.get("LicenseShortName", {}).get("value", "?"),
        "artist": strip_html(meta.get("Artist", {}).get("value", "")),
        "url": ii["url"],
        "thumb": ii.get("thumburl", ii["url"]),
        "page": ii.get("descriptionurl"),
    }


def search(query: str, kind: str, limit: int):
    data = api({
        "action": "query", "generator": "search", "gsrnamespace": 6,
        "gsrsearch": f"{query} {FILETYPE[kind]}", "gsrlimit": limit,
        "prop": "imageinfo", "iiprop": "url|size|mime|extmetadata", "iiurlwidth": 2000,
    })
    pages = data.get("query", {}).get("pages", [])
    if not pages:
        print("No hits. Try a shorter 1-2 word query or an English name.")
    for i, p in enumerate(pages):
        if "imageinfo" not in p:
            continue
        m = info(p)
        print(f"[{i}] {m['title']}\n    {m['width']}x{m['height']} {m['mime']} | {m['license']} | {m['artist'][:60]}\n    {m['url']}")


def get(title: str, out: Path, width: int):
    data = api({"action": "query", "titles": title, "prop": "imageinfo",
                "iiprop": "url|size|mime|extmetadata", "iiurlwidth": width})
    page = data["query"]["pages"][0]
    if "imageinfo" not in page:
        sys.exit(f"Not found: {title}")
    m = info(page)
    if m["mime"].startswith("video/"):
        sys.exit(f"Video file: stream the slice with ffmpeg instead:\n{m['url']}")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(http_get(m["thumb"]))
    credits_path = out.parent / "credits.json"
    credits = json.loads(credits_path.read_text()) if credits_path.exists() else {}
    credits[out.name] = {k: m[k] for k in ("title", "license", "artist", "page")}
    credits_path.write_text(json.dumps(credits, ensure_ascii=False, indent=2))
    print(f"Saved {out} ({m['license']})")


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--type", choices=FILETYPE, default="image")
    s.add_argument("--limit", type=int, default=12)
    g = sub.add_parser("get")
    g.add_argument("title")
    g.add_argument("out", type=Path)
    g.add_argument("--width", type=int, default=2000)
    a = ap.parse_args()
    if a.cmd == "search":
        search(a.query, a.type, a.limit)
    else:
        get(a.title, a.out, a.width)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.URLError as e:
        sys.exit(f"连不上 Wikimedia Commons：{e.reason}。检查网络或代理后重试，或改用 assets.md 里的其他公有领域来源。")
