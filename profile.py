"""Keep the profile's download and pull request shortcuts up to date."""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote_plus

ROOT = Path(__file__).resolve().parent
USER = "timrogoz5-afk"
FILTER = f"is:public is:pr is:merged author:{USER}"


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

    start, end = "<!-- links -->", "<!-- /links -->"
    readme = ROOT / "README.md"
    before, body = readme.read_text(encoding="utf-8").split(start)
    _, after = body.split(end)
    root = f"https://github.com/{USER}"
    release = f"Скачать Pulse {tag}".rstrip()
    links = (
        f"[{release}]({root}/umc22-pulse/releases/latest) · "
        f"[Принятые PR ({count})](https://github.com/search?q={quote_plus(FILTER)}&type=pullrequests) · "
        f"[Все репозитории]({root}?tab=repositories)"
    )
    readme.write_text(before + start + "\n" + links + "\n" + end + after, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    refresh()
