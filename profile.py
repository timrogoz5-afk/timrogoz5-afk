"""Draw the public profile with GitHub data and no external fonts or images."""
import json
import subprocess
from pathlib import Path
from html import escape

USER = "timrogoz5-afk"
ROOT = Path(__file__).resolve().parent
QUERY = """
query($login:String!, $filter:String!) {
  user(login:$login) {
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays {
        weekday contributionCount contributionLevel
      } } }
    }
    pulse:repository(name:"umc22-pulse") { ...project }
    browser:repository(name:"BrO2") { ...project }
  }
  search(type:ISSUE, query:$filter) { issueCount }
}
fragment project on Repository {
  isPrivate
  latestRelease { tagName publishedAt }
  releases(first:50) { nodes { isDraft releaseAssets(first:50) { nodes { downloadCount } } } }
}
"""
data = json.loads(subprocess.check_output([
    "gh", "api", "graphql", "-f", "query=" + QUERY, "-f", "login=" + USER,
    "-f", f"filter=is:public is:merged is:pr author:{USER}"
]))["data"]
user = data["user"]
projects = [user["pulse"], user["browser"]]
assert all(p and not p['isPrivate'] for p in projects)
calendar = user["contributionsCollection"]["contributionCalendar"]
palette = {
    "dark": ("#151b23","#0d1117","#3d444d","#f0f6fc","#a2abb6","#58a6ff","#3fb950",
             ["#212830","#0e4429","#006d32","#26a641","#39d353"]),
    "light": ("#f6f8fa","#ffffff","#d1d9e0","#1f2328","#59636e","#0969da","#1a7f37",
              ["#e6ebf0","#aceebb","#4ac26b","#2da44e","#116329"]),
}


def text(x,y,value,size=16,color=None,weight=400,anchor="start",cls=""):
    return (f'<text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}" '
            f'font-size="{size}" font-weight="{weight}" fill="{color or fg}">'
            f'{escape(str(value))}</text>\n')


def box(x,y,w,h,fill,r=7,stroke=None):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke or border}"/>\n'


def save(name,title,height,body):
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}">
<title>{escape(title)}</title>
<style>
text {{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Arial,sans-serif}}
.mobile {{display:none}}
@media(max-width:550px) {{
  .desktop {{display:none}}
  .mobile {{display:inline}}
  .title {{font-size:29px}}
  .desc {{font-size:22px}}
  .stat {{font-size:22px}}
}}
@media(prefers-reduced-motion:no-preference) {{
  .fruit {{animation:sway 3s ease-in-out infinite;transform-origin:20px 29px}}
  .leaf {{animation:wave 3s ease-in-out infinite;transform-origin:22px 15px}}
}}
@keyframes sway {{0%,100% {{transform:rotate(-7deg)}} 50% {{transform:translateY(-3px) rotate(8deg)}}}}
@keyframes wave {{45% {{transform:rotate(-13deg)}}}}
</style>
{box(.5,.5,839,height-1,panel)}
{body}</svg>
'''
    (ROOT / 'assets' / f'{name}-{theme}.svg').write_text(svg,encoding="utf-8",newline="\n")


def header():
    s = text(28,60,"prodbyexx1",38,fg,650)
    s += text(29,91,USER,20,muted)
    s += text(29,136,"Пишу музыку в FL Studio",19,fg,600,cls="desc")
    s += text(29,164,"и делаю софт для Windows.",18,muted,cls="desc")
    s += f'''<g transform="translate(270 19)"><g class="fruit">
<path fill="{green}" d="M17 13C4 12 1 24 5 42Q9 59 20 48C32 36 42 17 26 15Z"/>
<path fill="{panel}" d="M9 34Q7 19 15 18Q10 22 9 34"/>
<path class="leaf" fill="{levels[3]}" stroke="{panel}" d="M22 10Q12 1 1 14Q9 10 14 14Q12 31 28 19L37 27Q38 14 27 11L33 1Q27 0 22 10Z"/>
</g></g>'''
    s += box(420,20,399,154,bg)
    s += text(440,54,"Свежие релизы",17,fg,600,cls="desc")
    for i,project in enumerate(projects):
        y = 94 + i*48
        release = project["latestRelease"]
        s += f'<path stroke="{border}" d="M420 {y-26}h399"/>'
        s += f'<g transform="translate(441 {y-12})" stroke="{muted}" fill="none" stroke-width="1.6"><path d="M0 0h8l10 10-8 8L0 8Z"/><circle cx="5" cy="5" r="1"/></g>'
        s += text(470,y+3,["UMC22 Pulse","BrO2"][i],17,link,600,cls="desc")
        s += text(620,y+3,release["tagName"],16,muted,cls="desktop")
        s += text(799,y+3,release["publishedAt"][:10],15,muted,400,"end","desktop")
        s += text(798,y+3,release["tagName"],22,muted,400,"end","mobile")
    save("intro","prodbyexx1 · FL Studio · Windows",194,s)


def project_card(i,name,stack,description,detail):
    project = projects[i]
    downloads = sum(a['downloadCount'] for r in project['releases']['nodes']
                    if not r['isDraft'] for a in r['releaseAssets']['nodes'])
    s = f'<g transform="translate(26 21)" fill="none" stroke="{muted}" stroke-width="1.6"><path d="M0 17V3Q0 0 3 0H16V15H3a3 3 0 0 0 0 6h1M13 21h3v-6"/><path d="M7 18h3v5l-1.5-1L7 23z"/></g>'
    s += text(57,41,name,23,link,600,cls="title")
    s += text(812,40,stack,16,muted,400,"end","desc")
    s += text(26,82,description,19,fg,600,cls="desc")
    s += text(26,113,detail,17,muted,cls="desc")
    s += f'<path d="M1 137H839" stroke="{border}"/>'
    s += f'<circle cx="32" cy="164" r="5" fill="{green}"/>'
    s += text(47,170,project["latestRelease"]["tagName"],16,fg,500,cls="stat")
    s += text(157,170,f"Скачивания · {downloads}",16,muted,cls="stat")
    s += text(812,170,"Открыть проект ↗",16,link,500,"end","stat")
    save(["driver","browser"][i],name,192,s)


def activity():
    weeks = calendar["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    values = [calendar["totalContributions"], sum(d["contributionCount"]>0 for d in days),
              data["search"]["issueCount"]]
    s = text(26,37,"Активность на GitHub",19,fg,600,cls="title")
    s += f'<path d="M1 55H839" stroke="{border}"/>'
    for i,label in enumerate(["Вклады за год","Активные дни за год","Принятые PR за всё время"]):
        x = [26,264,535][i]
        s += text(x,98,values[i],30,fg,600)
        s += text(x,126,label,16,muted,cls="stat")
    levels_by_name = ["NONE","FIRST_QUARTILE","SECOND_QUARTILE","THIRD_QUARTILE","FOURTH_QUARTILE"]
    pitch = 790 / len(weeks)
    for x,w in enumerate(weeks):
        for d in w["contributionDays"]:
            color = levels[levels_by_name.index(d["contributionLevel"])]
            s += box(round(26+x*pitch,2),150+15*d["weekday"],round(pitch-3,2),12,color,2,"none")
    save("activity","Активность на GitHub",276,s)


for theme,(panel,bg,border,fg,muted,link,green,levels) in palette.items():
    header()
    project_card(0,"UMC22 Pulse","Rust · Windows x64",
                 "Неофициальный ASIO-драйвер для Behringer UMC22",
                 "Раздельная запись голоса и инструмента в FL Studio.")
    project_card(1,"BrO2","JavaScript · Electron",
                 "Портативный браузер для Windows",
                 "Импорт данных из Chrome и автозаполнение паролей.")
    activity()
