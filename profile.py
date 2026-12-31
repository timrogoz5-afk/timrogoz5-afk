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

DOWNLOAD = '<path d="M12 2v13m-6-6 6 6 6-6M3 16v5h18v-5"/>'
MERGE = '<circle cx="6" cy="5" r="3"/><circle cx="6" cy="19" r="3"/><circle cx="18" cy="16" r="3"/><path d="M6 8v8M6 8q1 8 9 8"/>'
FOLDER = '<path d="M2 5h8l2 3h10v12H2z"/>'


def shortcut(name, offset, width, icon, label, short):
    start = {"download": 36, "pulls": 46, "repos": 56}[name]
    compact = {"download": 35, "pulls": 58, "repos": 50}[name]
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 62">
  <title>{label}</title>
  <style>
    text {{font:500 16px "Segoe UI",Arial,sans-serif;fill:#c9d1d9}}
    .small {{display:none}}
    @media (max-width:190px) {{
      .wide {{display:none}}
      .small {{display:inline}}
      text {{font-size:24px}}
    }}
    @media (prefers-reduced-motion:no-preference) {{
      .icon {{animation:highlight 4.5s ease-in-out infinite -{offset/176:.1f}s}}
    }}
    @keyframes highlight {{0%,65%,100% {{stroke:#9198a1}} 83% {{stroke:#7ee787}}}}
  </style>
  <path transform="translate({-offset} 0)" fill="#161b22" stroke="#30363d" d="M.5 .5H799.5V49Q799.5 61.5 787 61.5H13Q.5 61.5 .5 49Z"/>
  <g stroke="#9198a1" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round">
    <g class="wide" transform="translate({start} 19)">
      <g class="icon">{icon}</g><text stroke="none" x="34" y="18">{label}</text>
    </g>
    <g class="small" transform="translate({compact} 16)">
      <g class="icon" transform="scale(1.25)">{icon}</g><text stroke="none" x="40" y="23">{short}</text>
    </g>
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
    download = shortcut("download", 0, 264, DOWNLOAD, f"Скачать {pulse}", pulse)
    pulls = shortcut("pulls", 264, 272, MERGE, f"Принятые PR · {count}", f"{count} PR")
    repos = shortcut("repos", 536, 264, FOLDER, "Репозитории", "Проекты")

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
