"""Keep the profile's download and pull request shortcuts up to date."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
USER = "timrogoz5-afk"
FILTER = f"is:public is:pr is:merged author:{USER}"

# The three links share a single 800-unit bar. Their widths match the HTML percentages.
DOWNLOAD = """<path fill="#56d364" d="M8 1h6v9h5v2h-2v2h-2v2h-2v2H9v-2H7v-2H5v-2H3v-2h5z"/>
    <path fill="#56d364" d="M1 17h3v3h14v-3h3v5H1z"/>"""
MERGE = """<path fill="#56d364" d="M4 5H7V18H4zM7 8h4v3h3v2h4v3h-5v-2h-3v-2H7z"/>
    <path fill="#56d364" fill-rule="evenodd" d="M3 0H8V2h2v5H8v2H3V7H1V2h2zM4 3v3h3V3z M3 14h5v2h2v5H8v2H3v-2H1v-5h2zM4 17v3h3v-3z M15 10h5v2h2v5h-2v2h-5v-2h-2v-5h2zM16 13v3h3v-3z"/>"""
FOLDER = """<path fill="#56d364" d="M1 2h9v2h2v1h9v2h2v12h-2v2H1z"/>
    <path fill="#56d364" d="M0 9h23v10h-2v2H2v-2H0z"/>
    <path fill="#56d364" d="M0 9h23v2H0z"/>"""


def shortcut(name, offset, width, icon, color, label, short):
    icon_x = {'download': 90, 'pulls': 83, 'repos': 68}[name]
    mobile_x = {'download': 84, 'pulls': 61, 'repos': 75}[name]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 56">
  <title>{label}</title>
  <style>
    text {{ font: 600 16px "Segoe UI", Arial, sans-serif; text-anchor: middle; fill: {color} }}
    .small {{ display: none }}
    @media (max-width: 190px) {{
      .wide {{ display: none }}
      .small {{ display: inline }}
      text {{ font-size: 26px }}
    }}
    @media (prefers-reduced-motion: no-preference) {{
      .download {{ animation: drop 2.8s ease-in-out infinite }}
      .pulls {{ animation: fade 2.8s ease-in-out infinite -.9s }}
      .repos {{ animation: tilt 2.8s ease-in-out infinite -1.8s; transform-origin: 12px 21px }}
    }}
    @keyframes drop {{ 0%,40%,100% {{ transform: translateY(0) }} 20% {{ transform: translateY(3px) }} }}
    @keyframes fade {{ 0%,40%,100% {{ opacity:1 }} 20% {{ opacity:.48 }} }}
    @keyframes tilt {{ 0%,40%,100% {{ transform: rotate(0) }} 20% {{ transform: rotate(-9deg) }} }}
  </style>
  <rect x="{-offset}" width="800" height="56" rx="8" fill="#161b22"/>
  <path d="M{264-offset} 14v28 M{536-offset} 14v28" stroke="#3d444d" stroke-width="2"/>
  <g class="wide">
    <g transform="translate({width//2-icon_x} 16)"><g class="{name}">{icon}</g></g>
    <text x="{width//2+17}" y="34">{label}</text>
  </g>
  <g class="small">
    <g transform="translate({width//2-mobile_x} 11) scale(1.45)"><g class="{name}">{icon}</g></g>
    <text x="{width//2+19}" y="36">{short}</text>
  </g>
</svg>
'''.encode()
    file = ASSETS / f"{name}-{hashlib.sha256(svg).hexdigest()[:10]}.svg"
    file.write_bytes(svg)
    return file


def refresh():
    query = f'''{{
      repository(owner: "{USER}", name: "umc22-pulse") {{ latestRelease {{ tagName }} }}
      search(type: ISSUE, query: "{FILTER}") {{ issueCount }}
    }}'''
    response = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={query}"])
    data = json.loads(response)["data"]
    tag = (data["repository"]["latestRelease"] or {}).get("tagName", "")
    if not re.fullmatch(r"v?[0-9]+(?:\.[0-9]+)*", tag) or len(tag) > 8:
        tag = ""
    count = data["search"]["issueCount"]
    if not count:
        raise RuntimeError("Empty pull request search")

    pulse = f"Pulse {tag}".rstrip()
    download = shortcut("download", 0, 264, DOWNLOAD, "#e6edf3", f"Скачать {pulse}", pulse)
    pulls = shortcut("pulls", 264, 272, MERGE, "#e6edf3", f"Принятые PR · {count}", f"{count} PR")
    repos = shortcut("repos", 536, 264, FOLDER, "#e6edf3", "Репозитории", "Проекты")

    start, end = "<!-- links -->", "<!-- /links -->"
    readme = ROOT / "README.md"
    before, body = readme.read_text(encoding="utf-8").split(start)
    _, after = body.split(end)
    root = f"https://github.com/{USER}"
    # Spaces between the three images can make GitHub wrap the last link.
    links = (
        f'<a href="{root}/umc22-pulse/releases/latest"><img width="33%" src="assets/{download.name}" alt="Скачать UMC22 {pulse} для Windows"></a>'
        f'<a href="https://github.com/search?q={quote_plus(FILTER)}&amp;type=pullrequests"><img width="34%" src="assets/{pulls.name}" alt="Принятые PR ({count})"></a>'
        f'<a href="{root}?tab=repositories"><img width="33%" src="assets/{repos.name}" alt="Все репозитории"></a>'
    )
    readme.write_text(before + start + "\n" + links + "\n" + end + after, encoding="utf-8", newline="\n")
    for old in ASSETS.glob("*.svg"):
        if old not in (download, pulls, repos) and re.fullmatch(r"(download|repos|pulls)-[a-f0-9]{10}\.svg", old.name):
            old.unlink()


if __name__ == "__main__":
    refresh()
