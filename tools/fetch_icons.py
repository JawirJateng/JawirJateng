"""Fetch language icons once and rasterise them to PNG.

The generator must not depend on a browser or SVG rasteriser at build time (the
GitHub runner has neither guaranteed), so icons are rasterised here and committed
under assets/icons/.
"""
import json
import subprocess
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "assets" / "icons" / "svg"
PNG = ROOT / "assets" / "icons"
RAW.mkdir(parents=True, exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

DEVICON = "https://raw.githubusercontent.com/devicons/devicon/master/icons/{0}/{0}-original.svg"
ICONS = {
    "html5": "html5",
    "css3": "css3",
    "javascript": "javascript",
    "typescript": "typescript",
    "python": "python",
    "java": "java",
    "c": "c",
    "cpp": "cplusplus",
    "csharp": "csharp",
    "go": "go",
    "rust": "rust",
    "php": "php",
    "ruby": "ruby",
    "swift": "swift",
    "kotlin": "kotlin",
    "dart": "dart",
    "shell": "bash",
    "react": "react",
    "vuejs": "vuejs",
    "nodejs": "nodejs",
    "laravel": "laravel",
    "tailwindcss": "tailwindcss",
    "jupyter": "jupyter",
    "r": "r",
    "svelte": "svelte",
    "docker": "docker",
    "mysql": "mysql",
    "postgresql": "postgresql",
    "figma": "figma",
    "sass": "sass",
    "lua": "lua",
    "scala": "scala",
    "elixir": "elixir",
    "haskell": "haskell",
    "matlab": "matlab",
    "perl": "perl",
    "powershell": "powershell",
    "solidity": "solidity",
    "latex": "latex",
    "markdown": "markdown",
    "vim": "vim",
    "unity": "unity",
    "blender": "blender",
    "nextjs": "nextjs/nextjs-original",
}

# Not in Devicon: fetched from Simple Icons at the same 96px size.
SIMPLE = {"qgis": "qgis", "arcgis": "arcgis"}

ok, fail = [], []
for name, slug in ICONS.items():
    dest = RAW / f"{name}.svg"
    if dest.exists() and dest.stat().st_size > 100:
        ok.append(name)
        continue
    try:
        req = urllib.request.Request(DEVICON.format(slug), headers={"User-Agent": "Mozilla/5.0"})
        data = urllib.request.urlopen(req, timeout=30).read()
        if b"<svg" not in data:
            raise ValueError("not svg")
        dest.write_bytes(data)
        ok.append(name)
    except Exception as exc:
        fail.append((name, str(exc)))

print("fetched", len(ok), "failed", fail)

SIMPLE_URL = "https://cdn.simpleicons.org/{0}"
for name, slug in SIMPLE.items():
    dest = RAW / f"{name}.svg"
    if dest.exists() and dest.stat().st_size > 100:
        continue
    data = urllib.request.urlopen(
        urllib.request.Request(SIMPLE_URL.format(slug), headers={"User-Agent": "Mozilla/5.0"}),
        timeout=30).read()
    dest.write_bytes(data)
    print("simple", name, len(data))

# Rasterise each SVG to a 96x96 transparent PNG via headless Chrome.
for svg in sorted(RAW.glob("*.svg")):
    html = svg.with_suffix(".svg.html")
    body = svg.read_text(encoding="utf-8")
    html.write_text(
        "<html><body style='margin:0;background:transparent'>"
        f"<div style='width:96px;height:96px'>{body}</div></body></html>",
        encoding="utf-8",
    )
    out = PNG / (svg.stem + ".png")
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
         "--default-background-color=00000000", "--window-size=96,96",
         f"--screenshot={out}", f"file:///{html.as_posix()}"],
        capture_output=True, check=False,
    )
    html.unlink(missing_ok=True)
    print(svg.stem, out.exists(), out.stat().st_size if out.exists() else 0)

print(json.dumps(sorted(p.stem for p in PNG.glob("*.png"))))
