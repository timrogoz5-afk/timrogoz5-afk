import hashlib
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import urlencode

USER = "timrogoz5-afk"
GH = "https://github.com"
ROOT = f"{GH}/{USER}"
assets = Path("assets")
assets.mkdir(exist_ok=True)


def api(*args):
    return json.loads(subprocess.check_output(["gh", "api", *args]))


def search(kind, q, count=1):
    return api("search/" + kind + "?" + urlencode(dict(
        q=f"author:{USER} is:public {q}", per_page=count,
        **({"sort": "committer-date"} if kind == "commits" else {}))))


def render(name, alt, draw):
    links = []
    for theme in ("dark", "light"):
        dark = theme == "dark"
        bg, panel, line, ink, muted, green, bright, blue = (
            ("#0d1117","#161b22","#30363d","#f0f6fc","#a0adba","#3fb950","#56d364","#79c0ff")
            if dark else
            ("#ffffff","#f6f8fa","#d1d9e0","#1f2328","#59636e","#1a7f37","#116329","#0969da"))
        shapes = []

        def rect(x,y,w,h,c,r=0,stroke="none"):
            shapes.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}"/>')

        def label(x,y,s,size=17,c=ink,bold=400,mono=False):
            font = "Consolas,monospace" if mono else "Segoe UI,Arial,sans-serif"
            shapes.append(f'<text x="{x}" y="{y}" fill="{c}" font-family="{font}" font-size="{size}" font-weight="{bold}">{s}</text>')

        height = {"cover":202,"browser":172,"activity":192}[name]
        rect(1,1,878,height-2,bg,16,line)
        if name == "cover":
            label(30,108,"prodbyexx1",61,ink,700)
            label(34,150,"@timrogoz5-afk",20,muted,500,True)
            purple = "#bc8cff" if dark else "#8250df"
            for x in range(438,846,16):
                for y in range(37,166,16):
                    rect(x-1,y-1,2,2,line,1)
            for color,path in [
                (blue,"M486 101 C526 101 510 53 550 53 H646 C686 53 670 101 710 101"),
                (purple,"M582 101 C622 101 606 149 646 149 H742 C782 149 766 101 806 101"),
                (green,"M438 101 H822")]:
                shapes.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="4"/>')
            for color,y,nodes in [(blue,53,[550,598,646]),(purple,149,[646,742]),
                                  (green,101,[438,486,582,710,822])]:
                for x in nodes:
                    rect(x-9,y-9,18,18,color,9)
                    rect(x-5,y-5,10,10,bg,5)
            rect(805,84,34,34,"none",17,green)
            rect(815,94,14,14,bright,7)
        elif name == "browser":
            label(30,52,"BrO2",36,ink,700)
            label(30,91,"Браузер для Windows",22)
            label(30,137,"JavaScript   /   Electron",17,muted,500,True)
            rect(471,24,375,124,panel,10,line)
            for i,c in enumerate(["#f78166","#d29922",green]):
                rect(487+i*15,38,9,9,c,5)
            rect(546,33,130,24,bg,5)
            label(557,50,"BrO2",14,ink,600)
            rect(483,63,350,24,bg,9,line)
            label(495,80,"bro2://newtab",13,muted,400,True)
            for i in range(4):
                rect(484+89*i,98,80,37,bg,6,line)
                rect(495+89*i,110,13,13,[green,blue,"#a371f7","#d29922"][i],4)
                rect(515+89*i,114,37,5,line,2)
        else:
            label(30,38,"Вклад за последние 12 месяцев",19,ink,600)
            for i,(v,s) in enumerate(draw):
                x = 30+i*148
                label(x,105,v,40,ink,700)
                label(x,141,s,16,muted)
            label(492,38,"Активность по неделям",17,muted)
            for i,v in enumerate(weeks):
                h = max(4,round(94*v/max(1,max(weeks))))
                rect(492+i*15,148-h,11,h,green if v else line,3)
            label(492,172,"24 недели",13,muted)
            label(792,172,"сейчас",13,muted)
        data = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 {height}">' +
                "".join(shapes) + "</svg>\n").encode()
        target = assets / f"{name}-{theme}-{hashlib.sha256(data).hexdigest()[:12]}.svg"
        target.write_bytes(data)
        keep.add(target)
        links.append(target.as_posix())
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{links[0]}">'
            f'<img width="100%" src="{links[1]}" alt="{alt}"></picture>')


stats = api("graphql","-f", 'query={user(login:"timrogoz5-afk"){contributionsCollection{'
            'totalCommitContributions totalPullRequestContributions totalIssueContributions '
            'contributionCalendar{weeks{contributionDays{contributionCount}}}}}}')["data"]["user"]["contributionsCollection"]
weeks = [sum(d["contributionCount"] for d in w["contributionDays"])
         for w in stats["contributionCalendar"]["weeks"][-24:]]
metrics = [(stats["total"+key+"Contributions"], title) for key,title in
           [("Commit","Коммиты"),("PullRequest","Pull requests"),("Issue","Issues")]]
keep = set()
cover = render("cover","prodbyexx1 · @timrogoz5-afk",None)
browser = render("browser","BrO2 · Браузер для Windows · JavaScript и Electron",None)
activity = render("activity"," · ".join(f"{title} {n}" for n,title in metrics),metrics)
projects = []
for repo,desc in [("camarades","Панель управления, лимиты моделей и настройка 2FA"),
                  ("P3P3DS","Проверка текстур и тесты вычислений для порта на 3DS"),
                  ("BYDLO","Настройки прокси и документация")]:
    query = f"repo:endercodezz/{repo} is:pr is:merged"
    total = search("issues",query)["total_count"]
    url = f"{GH}/endercodezz/{repo}/pulls?" + urlencode({"q":f"is:pr is:merged author:{USER}"})
    if total:
        projects.append(f"| [{repo}]({url}) | {desc} | [{total}]({url}) |")

commits = []
for item in search("commits",f"-merge:true -repo:{USER}/{USER}",12)["items"]:
    repo = item["repository"]
    if repo["private"]:
        continue
    title = item["commit"]["message"].splitlines()[0].strip()
    if not title:
        continue
    title = title if len(title)<=78 else title[:75]+"…"
    title = re.sub(r'([^\w\s])', lambda m: f"&#{ord(m[0])};", title)
    date = item["commit"]["committer"]["date"][:10]
    commits.append(f'| {date} | [`{item["sha"][:7]}`]({item["html_url"]}) | **{repo["name"]}** · {title} |')
    if len(commits)==4:
        break
if not commits:
    raise RuntimeError("Empty commit feed")

readme = f'''{cover}

<p align="center">
  <a href="{ROOT}/BrO2"><b>BrO2</b></a>　·　<a href="https://muz.lc/prodbyexx1"><b>Музыка</b></a>　·　<a href="{ROOT}?tab=repositories"><b>Репозитории</b></a>　·　<a href="{GH}/pulls?q=is%3Apr+author%3A{USER}+is%3Amerged"><b>Принятые PR</b></a>
</p>

Делаю [BrO2]({ROOT}/BrO2) — браузер для Windows на Electron. В нём интерфейс и сайты работают в отдельных представлениях, а закладки и пароли можно перенести из Chrome.

<a href="{ROOT}/BrO2">{browser}</a>

## Вклад в open source

| Проект | Над чем работал | Принято PR |
| :--- | :--- | ---: |
{chr(10).join(projects)}

## Активность на GitHub

{activity}

### Последние коммиты

| Дата | Коммит | Изменение |
| :--- | :--- | :--- |
{chr(10).join(commits)}

<sub>Публичные данные GitHub · [Автообновление каждые 6 часов]({ROOT}/{USER}/actions/workflows/refresh.yml)</sub>
'''
Path("README.md").write_text(readme,encoding="utf-8",newline="\n")
for old in assets.glob("*.svg"):
    if old not in keep and re.fullmatch(r"(cover|browser|activity)-(dark|light)-[a-f0-9]{12}.svg",old.name):
        old.unlink()

