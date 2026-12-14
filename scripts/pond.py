"""Render the profile banner and the koi-pond contribution graph as animated SVGs.

Needs only the Python standard library.
  GITHUB_TOKEN=... python scripts/pond.py            # real data
  python scripts/pond.py --sample                    # made-up data, for previewing
  python scripts/pond.py --empty                     # blank pond, before the first run
"""
import datetime as dt
import json
import os
import random
import sys
import urllib.request
from html import escape
from pathlib import Path

USER = os.environ.get("POND_USER", "mithunsidhaarth")
NAME = "Mithun Sidhaarth"
TAGLINE = "AI/ML engineering  ·  full-stack development"
OUT = Path(__file__).resolve().parent.parent / "assets"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

THEMES = {
    "light": dict(bg="#ffffff", edge="#d1d9e0", ink="#1f2328", dim="#59636e",
                  levels=["#ebedf0", "#aceebb", "#4ac26b", "#2da44e", "#116329"],
                  cat="#24292f", water="#54aeff"),
    "dark": dict(bg="#0d1117", edge="#30363d", ink="#f0f6fc", dim="#9198a1",
                 levels=["#1b222c", "#0e4429", "#006d32", "#26a641", "#39d353"],
                 cat="#c9d1d9", water="#58a6ff"),
}
KOI = {"Python": "#fb8c32", "TypeScript": "#4c8fe0", "JavaScript": "#e3b81f"}
SKIP = {"HTML", "CSS", "SCSS", "Jupyter Notebook", "Dockerfile"}
LEVEL = dict(NONE=0, FIRST_QUARTILE=1, SECOND_QUARTILE=2, THIRD_QUARTILE=3, FOURTH_QUARTILE=4)

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection { contributionCalendar {
      totalContributions
      weeks { contributionDays { date weekday contributionCount contributionLevel } }
    } }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      nodes { languages(first: 10) { edges { size node { name color } } } }
    }
  }
}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "koi-pond"},
    )
    with urllib.request.urlopen(req, timeout=60) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    user = body["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [[dict(date=d["date"], day=d["weekday"], n=d["contributionCount"],
                   level=LEVEL[d["contributionLevel"]]) for d in w["contributionDays"]]
             for w in cal["weeks"]]
    sizes, colors = {}, {}
    for repo in user["repositories"]["nodes"]:
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            if name not in SKIP:
                sizes[name] = sizes.get(name, 0) + edge["size"]
                colors[name] = KOI.get(name) or edge["node"]["color"] or "#8b949e"
    top = sorted(sizes, key=sizes.get, reverse=True)[:2]
    return weeks, cal["totalContributions"], [(n, colors[n]) for n in top]


def fake(empty=False):
    random.seed(7)
    today = dt.date.today()
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)
    weeks = []
    for i in range((today - start).days + 1):
        date = start + dt.timedelta(days=i)
        if i % 7 == 0:
            weeks.append([])
        level = 0 if empty else random.choices(range(5), [46, 27, 16, 8, 3])[0]
        weeks[-1].append(dict(date=date.isoformat(), day=i % 7, level=level,
                              n=level * 3 + (random.randrange(3) if level else 0)))
    total = sum(d["n"] for w in weeks for d in w)
    return weeks, total, [("Python", KOI["Python"]), ("TypeScript", KOI["TypeScript"])]


def shade(color, k=0.68):
    return "#" + "".join(f"{int(int(color[i:i + 2], 16) * k):02x}" for i in (1, 3, 5))


def streak(days):
    run, i = 0, len(days) - 1
    if i >= 0 and days[i]["n"] == 0:  # today is not over yet
        i -= 1
    while i >= 0 and days[i]["n"]:
        run, i = run + 1, i - 1
    return run


def text(x, y, s, size, fill, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>'


def svg(w, h, label, style, body, t):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-6 -6 {w + 12} {h + 12}" width="{w + 12}" height="{h + 12}" '
            f'role="img" aria-label="{escape(label)}" font-family="{FONT}">'
            f'<style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
            f'<rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t["bg"]}" stroke="{t["edge"]}"/>'
            f'{body}</svg>')


def swimmer(color):
    """A top-view koi facing right, centred on the origin."""
    dark = shade(color)
    return (f'<g class="tail"><path d="M-30 0 C-44 -4 -52 -18 -62 -16 C-54 -6 -54 6 -62 16 C-52 18 -44 4 -30 0Z" fill="{color}" opacity=".85"/></g>'
            f'<path d="M6 -10 C-2 -26 -14 -24 -18 -22 C-10 -18 -8 -12 -6 -9Z M6 10 C-2 26 -14 24 -18 22 C-10 18 -8 12 -6 9Z" fill="{color}" opacity=".7"/>'
            f'<path d="M34 0 C30 -14 8 -16 -10 -10 C-22 -6 -30 -2 -34 0 C-30 2 -22 6 -10 10 C8 16 30 14 34 0Z" fill="{color}"/>'
            f'<path d="M14 -11 C6 -6 0 -2 -6 -9 C0 -13 8 -13 14 -11Z M-8 4 C-2 -2 8 2 6 12 C0 13 -6 10 -8 4Z" fill="{dark}"/>'
            '<circle cx="24" cy="-5" r="2.2" fill="#14181f"/><circle cx="24" cy="5" r="2.2" fill="#14181f"/>')


def banner(t, koi):
    w, h = 880, 190
    body = ""
    for cx, cy, delay in ((650, 96, 0), (780, 60, -2.6), (560, 150, -4.1)):
        body += (f'<ellipse class="ripple" style="animation-delay:{delay}s" cx="{cx}" cy="{cy}" rx="52" ry="26" '
                 f'fill="none" stroke="{t["water"]}" stroke-width="1.5"/>')
    for (name, color), cls in zip(koi, ("a", "b")):
        body += f'<g class="swim {cls}">{swimmer(color)}</g>'
    body += text(40, 92, NAME, 40, t["ink"], 'font-weight="700"')
    body += text(40, 126, TAGLINE, 16, t["dim"])
    style = (".swim{offset-rotate:auto;animation:go 14s linear infinite}"
             ".a{offset-path:path('M520 95 C520 20 830 20 830 95 C830 170 520 170 520 95Z');transform:none}"
             ".b{offset-path:path('M520 95 C520 20 830 20 830 95 C830 170 520 170 520 95Z');animation-delay:-7s;offset-distance:50%}"
             "@keyframes go{from{offset-distance:0%}to{offset-distance:100%}}"
             ".tail{transform-origin:-30px 0;animation:wag .9s ease-in-out infinite alternate}"
             "@keyframes wag{from{transform:rotate(-14deg)}to{transform:rotate(14deg)}}"
             ".ripple{transform-box:fill-box;transform-origin:center;opacity:0;animation:rip 6s ease-out infinite}"
             "@keyframes rip{0%{transform:scale(.2);opacity:.55}100%{transform:scale(1.3);opacity:0}}")
    return svg(w, h, f"{NAME}. {TAGLINE}", style, body, t)


FISH = ["##.......#####....",
        "###....#########..",
        ".###..###########.",
        "..##############e#",
        ".###..###########.",
        "###....#########..",
        "##.......#####...."]


def block_koi(color, x0, y0, cell):
    """The square-pixel koi. The first three columns are the tail, which has two poses."""
    parts = {"body": "", "t1": "", "t2": ""}
    for row, line in enumerate(FISH):
        for col, ch in enumerate(line):
            if ch == ".":
                continue
            fill = color
            if (col - 12) ** 2 + (row - 2) ** 2 <= 5 or (col - 7) ** 2 + (row - 4) ** 2 <= 3:
                fill = shade(color)
            if ch == "e":
                fill = "#14181f"
            rect = lambda r: f'<rect x="{x0 + col * cell}" y="{y0 + r * cell}" width="12" height="12" rx="2.5" fill="{fill}"/>'
            if col < 3:
                parts["t1"] += rect(row)
                parts["t2"] += rect(min(6, max(0, row + (1 if row < 3 else -1))))
            else:
                parts["body"] += rect(row)
    return f'{parts["body"]}<g class="t1">{parts["t1"]}</g><g class="t2">{parts["t2"]}</g>'


def pond(t, weeks, total, koi, empty):
    w, h, cell, x0, y0 = 880, 340, 15, 42, 170
    days = [d for week in weeks for d in week]
    best_week, best = max(((i, d) for i, week in enumerate(weeks) for d in week), key=lambda p: p[1]["n"])
    if empty or not best["n"]:
        best_week, best = 30, dict(date=days[-1]["date"], day=3, n=0)

    body = text(x0, 44, "The pond", 20, t["ink"], 'font-weight="700"')
    if empty:
        line = "Waiting for the first update"
    else:
        line = f"{total:,} contributions in the last year  ·  {streak(days)}-day streak"
    body += text(x0, 68, line, 14, t["dim"])

    last = ""
    for i, week in enumerate(weeks):
        month = dt.date.fromisoformat(week[0]["date"]).strftime("%b")
        if month != last and i < len(weeks) - 2 and (i or week[0]["date"][8:] < "15"):
            body += text(x0 + i * cell, y0 + 7 * cell + 14, month, 11, t["dim"])
        last = month
        for d in week:
            body += (f'<rect x="{x0 + i * cell}" y="{y0 + d["day"] * cell}" width="12" height="12" rx="2.5" '
                     f'fill="{t["levels"][d["level"]]}"/>')

    # A busier yesterday means faster koi.
    yesterday = days[-2]["n"] if len(days) > 1 else 0
    seconds = max(14, 30 - yesterday)

    # Koi swim left to right in whole-cell steps, half a lap apart so they never collide.
    lap = len(weeks) + len(FISH[0])
    body += f'<clipPath id="water"><rect x="{x0}" y="{y0}" width="{len(weeks) * cell - 3}" height="{7 * cell - 3}"/></clipPath>'
    body += '<g clip-path="url(#water)">'
    for n, (_, color) in enumerate(koi):
        start = x0 - len(FISH[0]) * cell
        rest = (len(FISH[0]) + 6 + n * 26) * cell
        body += (f'<g class="lap" style="animation-delay:{-n * seconds / 2}s" transform="translate({rest} 0)">'
                 f'{block_koi(color, start, y0, cell)}</g>')
    body += "</g>"

    # The cat perches over the busiest day and reaches down to it.
    px = x0 + best_week * cell + 6
    py = y0 + best["day"] * cell + 6
    flip = -1 if px > 700 else 1
    c, eye = t["cat"], "#ffd33d"
    top = y0 - 8
    body += (f'<circle class="ring" cx="{px}" cy="{py}" r="11" fill="none" stroke="{t["ink"]}" stroke-width="2"/>'
             f'<g transform="translate({px} {top}) scale({flip} 1)">'
             f'<path class="sway" d="M54 -10 C118 -10 108 -72 82 -66" fill="none" stroke="{c}" stroke-width="14" stroke-linecap="round"/>'
             f'<ellipse cx="34" cy="-25" rx="46" ry="29" fill="{c}"/>'
             f'<circle cx="-6" cy="-40" r="28" fill="{c}"/>'
             f'<path d="M-33 -48 L-30 -84 L-9 -66Z M2 -66 L22 -83 L22 -48Z" fill="{c}"/>')
    for ex in (-17, 4):
        body += (f'<g class="blink"><ellipse cx="{ex}" cy="-40" rx="6.5" ry="7.5" fill="{eye}"/>'
                 f'<circle cx="{ex - 1}" cy="-37" r="3.2" fill="#14181f"/></g>')
    reach = py - top
    body += (f'<g class="paw"><rect x="-8" y="-22" width="16" height="{reach + 26}" rx="8" fill="{c}" '
             f'stroke="{t["bg"]}" stroke-width="2.5"/>'
             f'<ellipse cx="0" cy="{reach + 1}" rx="12" ry="10" fill="{c}" stroke="{t["bg"]}" stroke-width="2"/>'
             f'<path d="M-4 {reach + 5}v5 M4 {reach + 5}v5" stroke="{t["bg"]}" stroke-width="1.5"/></g></g>')

    lx = x0
    for name, color in koi:
        body += f'<rect x="{lx}" y="{h - 36}" width="12" height="12" rx="2.5" fill="{color}"/>'
        body += text(lx + 20, h - 26, f"{name} koi", 13, t["dim"])
        lx += 40 + len(name) * 8 + 40
    if best["n"]:
        date = dt.date.fromisoformat(best["date"])
        body += text(x0 + len(weeks) * cell - 3, h - 26,
                     f"The cat is after {date.day} {date:%b}: {best['n']} contributions", 13, t["dim"],
                     'text-anchor="end"')

    style = (f".lap{{animation:lap {seconds}s steps({lap}) infinite}}"
             f"@keyframes lap{{from{{transform:translateX(0)}}to{{transform:translateX({lap * cell}px)}}}}"
             ".t1{animation:f1 .8s steps(1) infinite}.t2{opacity:0;animation:f2 .8s steps(1) infinite}"
             "@keyframes f1{0%{opacity:1}50%{opacity:0}}@keyframes f2{0%{opacity:0}50%{opacity:1}}"
             ".paw{transform-box:fill-box;transform-origin:top;animation:bat 3.2s ease-in-out infinite}"
             "@keyframes bat{0%,55%,100%{transform:scaleY(.82)}68%,82%{transform:scaleY(1)}}"
             ".sway{transform-origin:54px -10px;animation:sway 2.4s ease-in-out infinite alternate}"
             "@keyframes sway{from{transform:rotate(-7deg)}to{transform:rotate(9deg)}}"
             ".blink{transform-box:fill-box;transform-origin:center;animation:blink 5s infinite}"
             "@keyframes blink{0%,94%,100%{transform:scaleY(1)}97%{transform:scaleY(.1)}}"
             ".ring{transform-box:fill-box;transform-origin:center;animation:ring 3.2s ease-out infinite}"
             "@keyframes ring{0%,60%{transform:scale(.5);opacity:0}70%{opacity:.9}100%{transform:scale(1.8);opacity:0}}")
    return svg(w, h, f"Contribution graph with koi swimming across it and a cat watching. {line}", style, body, t)


def main():
    empty = "--empty" in sys.argv
    weeks, total, koi = fake(empty) if empty or "--sample" in sys.argv else fetch()
    koi = koi or [("Python", KOI["Python"])]
    OUT.mkdir(exist_ok=True)
    for mode, theme in THEMES.items():
        (OUT / f"banner-{mode}.svg").write_text(banner(theme, koi), encoding="utf-8")
        (OUT / f"pond-{mode}.svg").write_text(pond(theme, weeks, total, koi, empty), encoding="utf-8")


if __name__ == "__main__":
    main()
