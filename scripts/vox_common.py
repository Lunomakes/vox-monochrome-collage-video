import argparse
import json
import os
import re
import shlex
import sys
import tempfile
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1]
HF = ("npx", "--yes", "hyperframes@0.9.72")
FONT_NAMES = (
    "SourceHanSerifSC-Bold.otf", "SourceHanSerifSC-Heavy.otf",
    "ChillDINGothicVF.ttf", "AlimamaShuHeiTi-Bold.otf",
)
CONFIG = re.compile(r"(\bconst CONFIG\s*=\s*)(\{.*?\})(?=;\s*(?:\n|</script>))", re.S)
SETTINGS = {"VOX_FONT_DIR", "VOX_SFX_DIR", "VOX_DELIVERY_DIR", "VOX_WATERMARK"}


def setting_values():
    path = Path.home() / ".config/vox-collage/config.env"
    values = {}
    if path.is_file():
        for number, line in enumerate(path.read_text().splitlines(), 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            name, sep, raw = line.removeprefix("export ").partition("=")
            name = name.strip()
            if name not in SETTINGS or not sep:
                raise ValueError(f"{path}:{number} 配置项无效")
            if name not in os.environ:
                raw = raw.strip()
                if raw.startswith(('"', "'")):
                    parts = shlex.split(raw, comments=True)
                    if len(parts) != 1:
                        raise ValueError(f"{path}:{number} 配置值无效")
                    raw = parts[0]
                values[name] = raw
    return values | {key: os.environ[key] for key in SETTINGS if key in os.environ}


def setting_path(value):
    return Path(value.replace("${HOME}", str(Path.home())).replace("$HOME", str(Path.home()))).expanduser()


def find_font(name):
    custom = setting_values().get("VOX_FONT_DIR")
    locations = [setting_path(custom)] if custom else []
    locations.append(Path.home() / "Library/Fonts")
    return next((path / name for path in locations if (path / name).is_file()), None)


def read_config(html):
    import json5

    match = CONFIG.search(html)
    if not match:
        raise ValueError("找不到模板 CONFIG")
    return json5.loads(match[2])


def update_config(html, config):
    data = json.dumps(config, ensure_ascii=False, allow_nan=False).replace("<", "\\u003c")
    return CONFIG.sub(lambda match: match[1] + data, html, count=1)


def asset_paths(value):
    if isinstance(value, str) and value.startswith("assets/"):
        yield value
    elif isinstance(value, (dict, list)):
        for item in value.values() if isinstance(value, dict) else value:
            yield from asset_paths(item)


def active_scene_config(config):
    if config.get("surface") == "paper":
        return {key: value for key, value in config.items() if key != "bg"}
    return config


def write_text(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as handle:
        handle.write(content)
    os.replace(handle.name, path)


def write_json(path, data):
    write_text(path, json.dumps(data, ensure_ascii=False, indent=2) + "\n")


def project_args(description):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("project", type=Path)
    return parser.parse_args().project.resolve()


if __name__ == "__main__":
    if sys.argv[1] == "fonts":
        for name in FONT_NAMES:
            if not find_font(name):
                print(name)
    elif sys.argv[1] == "setting" and sys.argv[2] in SETTINGS:
        value = setting_values().get(sys.argv[2], "")
        print(setting_path(value).resolve() if value else "")
