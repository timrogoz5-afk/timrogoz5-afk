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


def fl_studio(ink, muted, bg):
    # One beat every 500 ms. Stagger the meters outward from the fruit.
    bars = []
    for i, h in enumerate((16, 36, 58, 30, 44, 18, 30, 48, 23, 12, 26, 13, 6)):
        bars.append(f'<rect x="{73 + i * 8}" y="{-h / 2:g}" width="4" height="{h}" '
                    f'rx="2" opacity="{0.9 - i * .05:.2f}" style="animation-delay:-{1000 - 36*i}ms"/>')
    return f'''
<style>
  @media (prefers-reduced-motion: no-preference) {{
    #fruit {{ transform-origin: 44px 98px; animation: bounce 2s ease-in-out infinite }}
    #leaves {{ transform-origin: 51px 44px; animation: sway 1s ease-in-out -80ms infinite }}
    #meter rect {{ animation: level 1s ease-in-out infinite }}
    .glint {{ animation: sweep 4s ease-in-out infinite }}
  }}
  @keyframes bounce {{
    0%, 50%, 100% {{ transform: translateY(3px) rotate(0deg) scale(1.05, .94) }}
    11% {{ transform: translateY(-9px) rotate(-6deg) scale(.98, 1.02) }}
    25%, 75% {{ transform: translateY(2px) rotate(0deg) scale(1.03, .97) }}
    36%, 86% {{ transform: translateY(-6px) rotate(5deg) scale(.99, 1.01) }}
    61% {{ transform: translateY(-6px) rotate(-4deg) scale(.99, 1.01) }}
  }}
  @keyframes sway {{
    0%, 100% {{ transform: rotate(4deg) }}
    50% {{ transform: rotate(-4deg) }}
  }}
  @keyframes level {{
    0%, 100% {{ transform: scaleY(1.25) }}
    20%, 72% {{ transform: scaleY(.32) }}
    34%, 86% {{ transform: scaleY(.64) }}
    50% {{ transform: scaleY(1) }}
  }}
  @keyframes sweep {{
    0%, 60% {{ transform: translateX(0) }}
    100% {{ transform: translateX(210px) }}
  }}
</style>
<defs>
  <linearGradient id="finish" x2="35%" y2="100%">
    <stop stop-color="{ink}"/>
    <stop offset="1" stop-color="{ink}" stop-opacity=".76"/>
  </linearGradient>
  <linearGradient id="shine">
    <stop stop-color="white" stop-opacity="0"/>
    <stop offset=".5" stop-color="white" stop-opacity=".5"/>
    <stop offset="1" stop-color="white" stop-opacity="0"/>
  </linearGradient>
  <clipPath id="body">
    <path d="M31 46 C12 48 4 62 3 92 C1 123 9 153 24 153 C38 153 62 120 76 94 Q84 79 82 73 L73 63 C64 79 46 86 36 70 Q29 61 31 46 Z"/>
  </clipPath>
  <clipPath id="crown">
    <path d="M2 36 Q21 6 55 31 Q66 10 84 1 Q86 1 85 4 Q68 16 60 34 C90 35 105 53 96 79 Q88 77 73 56 C62 79 42 79 36 60 Q33 51 37 40 Q23 40 6 46 Q9 34 27 31 Q13 31 2 36 Z"/>
  </clipPath>
  <g id="surface">
    <rect width="100" height="155" fill="url(#finish)"/>
    <g class="glint"><rect x="-55" width="50" height="155" fill="url(#shine)" transform="skewX(-18)"/></g>
  </g>
  <g id="meter" fill="{muted}">{''.join(bars)}</g>
</defs>
<g transform="translate(677 102)">
  <use href="#meter"/>
  <use href="#meter" transform="scale(-1 1)"/>
</g>
<g transform="translate(627 23) scale(1.02)">
  <g id="fruit">
    <use href="#surface" clip-path="url(#body)"/>
    <path fill="{bg}" d="M12 85 Q11 62 26 55 Q17 65 16 85 Q14 90 12 85 Z"/>
    <g id="leaves"><use href="#surface" clip-path="url(#crown)"/></g>
  </g>
</g>'''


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
            shapes.append(fl_studio(ink, muted, bg))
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
cover = render("cover","prodbyexx1 · @timrogoz5-afk · FL Studio",None)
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

