"""Refresh the release and contribution links in the profile README."""
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import quote_plus

USER = "timrogoz5-afk"
PROJECTS = {
    "BYDLO": "добавил проверку задержки серверов и настройку системного прокси в macOS.",
    "camarades": "собрал лимиты команды, моделей и ключей на одном экране.",
    "P3P3DS": "добавил проверку текстур и тесты округления для порта на 3DS.",
}
README = Path(__file__).with_name("README.md")


def refresh():
    filters = f"is:pr is:merged author:{USER}"
    searches = "\n".join(
        f'{repo}: search(type: ISSUE, query: "repo:endercodezz/{repo} {filters} is:public") {{ issueCount }}'
        for repo in PROJECTS
    )
    query = f'''{{
      repository(owner: "{USER}", name: "umc22-pulse") {{ latestRelease {{ tagName }} }}
      {searches}
    }}'''
    response = subprocess.check_output(["gh", "api", "graphql", "-f", f"query={query}"])
    data = json.loads(response)["data"]
    tag = (data["repository"]["latestRelease"] or {}).get("tagName", "")
    if not re.fullmatch(r"v?\d+(?:\.\d+)*", tag):
        tag = ""

    items = []
    for repo, desc in PROJECTS.items():
        total = data[repo]["issueCount"]
        if total:
            url = f"https://github.com/endercodezz/{repo}"
            prs = f"{url}/pulls?q={quote_plus(filters)}"
            items.append(f"- В [{repo}]({url}) {desc} [{total} PR]({prs})")
    if not items:
        raise RuntimeError("Empty contribution results")

    text = README.read_text(encoding="utf-8")
    for section, content in (("release", f" {tag}" if tag else ""),
                             ("projects", "\n" + "\n".join(items) + "\n")):
        start, end = f"<!-- {section} -->", f"<!-- /{section} -->"
        before, body = text.split(start)
        _, after = body.split(end)
        text = before + start + content + end + after
    README.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    refresh()
