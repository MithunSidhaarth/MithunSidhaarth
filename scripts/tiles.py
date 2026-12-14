"""Render the bento tiles and write README.md. Standard library only.

Edit the text below, then run:  python scripts/tiles.py
"""
import base64
import urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "tiles"
PICS = ROOT / "assets" / "projects"
SITE = "https://mithunsidhaarth.in"
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"

ABOUT = ("I'm an AI/ML engineering student at BMS College of Engineering, Bangalore (2024–2028), and a "
         "full-stack developer who builds AI-powered applications, production platforms, and client websites "
         "end to end. I work across backend systems, data pipelines, and interfaces, with a focus on shipping "
         "things that actually work in production, not just demos.")
NOTE = ("The full, always-current project archive and writing live on my portfolio site rather than being "
        "duplicated here.")
STACK = [  # title, tools, accent
    ("Backend", "Python · FastAPI · PostgreSQL · SQLAlchemy · Celery + Redis", "#4c8fe0"),
    ("Frontend", "React · TypeScript · Vite · Tailwind CSS", "#3fb950"),
    ("Geospatial", "MapLibre GL · Sentinel-2 / STAC (rasterio, pystac-client)", "#f2cc60"),
    ("AI", "Applied AI/ML (Groq, LLM-driven features)", "#ff7b9c"),
]
PROJECTS = [  # name, slug on the portfolio, one line
    ("NeuraSpace", "neuraspace", "An operating system for intelligence"),
    ("Aeris", "aeris", "Satellite imagery turned into Earth observation intelligence"),
    ("OutreachOS", "outreachos", "Self-hosted CRM for founder and internship outreach"),
    ("Nirvah", "nirvah", "Connects donors and NGOs, and tracks every donation"),
    ("Ravel", "ravel", "Chrome extension: close any tab without losing your place"),
    ("Cue", "cue", "A notch for Windows, with a character living in it"),
    ("Provenant", "provenant", "A firewall between AI agents and their tools"),
    ("Adyu", "adyu", "A free AI email signature studio"),
    ("Portfolio Console", "portfolio-console", "A terminal-styled portfolio you navigate by command"),
]

FULL, THIRD, TWO_THIRDS, HALF = 892, 892 / 3, 892 * 2 / 3, 446
BG, EDGE, INK, SOFT, DIM, LINK = "#151b23", "#30363d", "#f0f6fc", "#c9d1d9", "#9198a1", "#79c0ff"


def wrap(s, size, width, bold=False):
    """Greedy wrap using an average glyph width, generous enough for any system font."""
    limit = int(width / (size * (0.58 if bold else 0.53)))
    lines = [""]
    for word in s.split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > limit:
            lines.append("")
        lines[-1] = f"{lines[-1]} {word}".strip()
    return lines


def text(x, y, s, size, fill, weight=400):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{fill}">{escape(s)}</text>'


def para(x, y, s, size, fill, width, lead, weight=400):
    lines = wrap(s, size, width, weight >= 600)
    return "".join(text(x, y + i * lead, line, size, fill, weight) for i, line in enumerate(lines)), y + len(lines) * lead


def tile(name, w, h, body, label, bg=BG, edge=EDGE):
    """A card with a 6px transparent gutter, so tiles placed side by side line up."""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.2f} {h}" width="{w:.0f}" height="{h}" '
           f'role="img" aria-label="{escape(label)}" font-family="{FONT}">'
           f'<rect x="6.5" y="6.5" width="{w - 13:.2f}" height="{h - 13}" rx="18" fill="{bg}" stroke="{edge}"/>'
           f'{body}</svg>')
    (OUT / f"{name}.svg").write_text(svg, encoding="utf-8")


def picture(slug):
    """The project's preview image from the portfolio. The last good copy is kept if a download fails."""
    file = PICS / f"{slug}.jpg"
    url = f"{SITE}/assets/og/projects-{slug}.jpg"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (profile-readme)"})
        with urllib.request.urlopen(req, timeout=30) as res:
            data = res.read()
        if data[:2] != b"\xff\xd8":
            raise ValueError("not a JPEG")
        PICS.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)
    except (OSError, ValueError) as err:
        print(f"{slug}: {err}")
    return base64.b64encode(file.read_bytes()).decode() if file.exists() else None


def project_tile(name, slug, line):
    data = picture(slug)
    body, top = "", 0
    if data:
        w = THIRD - 14
        # The preview images are 1200 x 630 cards; show only the screenshot on their right-hand side.
        crop_x, crop_y, crop_w, crop_h = 636, 75, 564, 400
        top = round(w * crop_h / crop_w)
        body = (f'<clipPath id="c"><path d="M7 25 Q7 7 25 7 H{THIRD - 25:.2f} Q{THIRD - 7:.2f} 7 {THIRD - 7:.2f} 25 '
                f'V{7 + top} H7Z"/></clipPath><g clip-path="url(#c)"><svg x="7" y="7" width="{w:.2f}" height="{top}" '
                f'viewBox="{crop_x} {crop_y} {crop_w} {crop_h}" preserveAspectRatio="xMidYMid slice">'
                f'<image width="1200" height="630" href="data:image/jpeg;base64,{data}"/></svg></g>')
    lines, _ = para(26, top + 68, line, 14, DIM, THIRD - 52, 21)
    tile(slug, THIRD, top + 128, body + text(26, top + 42, name, 20, INK, 700) + lines, f"{name}: {line}")


def cell(src, width, alt, href=None):
    img = f'<img src="{src}" width="{width}" align="top" alt="{escape(alt)}" />'
    return f'<a href="{href}">{img}</a>' if href else img


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    path = lambda name: f"assets/tiles/{name}.svg"
    top = [cell("assets/banner-dark.svg", "100%", "Mithun Sidhaarth. AI/ML engineering and full-stack development")]

    h = 268
    body, _ = para(28, 74, ABOUT, 17, INK, TWO_THIRDS - 56, 27)
    tile("about", TWO_THIRDS, h, text(28, 40, "About", 13, DIM, 700) + body, ABOUT)
    top.append(cell(path("about"), "66.6%", ABOUT))
    body = (text(28, 40, "Studying", 13, "#3b2000", 700)
            + text(28, 96, "AI/ML", 36, "#1a0f02", 800) + text(28, 138, "at BMSCE", 36, "#1a0f02", 800)
            + text(28, 184, "Bangalore, 2024–2028", 15, "#1a0f02", 600))
    tile("studying", THIRD, h, body, "Studying AI/ML at BMSCE, Bangalore, 2024 to 2028", "#fb8c32", "#fb8c32")
    top.append(cell(path("studying"), "33.3%", "Studying AI/ML at BMSCE, 2024 to 2028"))

    def stack(i, h):
        title, tools, accent = STACK[i]
        body, _ = para(28, 72, tools, 15, INK, THIRD - 56, 23, 600)
        name = title.lower()
        tile(name, THIRD, h, text(28, 40, title, 13, accent, 700) + body, f"{title}: {tools}")
        top.append(cell(path(name), "33.3%", f"{title}: {tools}"))

    for i in range(3):
        stack(i, 150)
    stack(3, 190)

    body, _ = para(28, 70, NOTE, 13, SOFT, THIRD - 56, 20)
    tile("writing", THIRD, 190, text(28, 40, "Writing", 13, DIM, 700) + body
         + text(28, 164, "Read the blog →", 16, LINK, 700), f"Writing. {NOTE} Read the blog")
    top.append(cell(path("writing"), "33.3%", f"Read the blog. {NOTE}", f"{SITE}/#blog"))
    body = (text(28, 40, "Portfolio", 13, DIM, 700) + text(28, 106, "mithunsidhaarth.in", 22, INK, 800)
            + text(28, 164, "Visit the site →", 16, LINK, 700))
    tile("portfolio", THIRD, 190, body, "Portfolio: mithunsidhaarth.in")
    top.append(cell(path("portfolio"), "33.3%", "Portfolio: mithunsidhaarth.in", SITE))

    top.append(cell("assets/pond-dark.svg", "100%",
                    "Contribution graph with koi swimming across it and a cat reaching for the busiest day"))

    grid = []
    for name, slug, line in PROJECTS:
        project_tile(name, slug, line)
        grid.append(cell(path(slug), "33.3%", f"{name}: {line}", f"{SITE}/projects/{slug}/"))
    for slug, label, href in (("all-projects", "All projects →", f"{SITE}/#projects"),
                              ("all-repos", "All repositories →",
                               "https://github.com/mithunsidhaarth?tab=repositories")):
        body = f'<text x="{HALF / 2}" y="39" font-size="16" font-weight="700" fill="{INK}" text-anchor="middle">{escape(label)}</text>'
        tile(slug, HALF, 66, body, label[:-2])
        grid.append(cell(path(slug), "49.9%", label[:-2], href))

    # No whitespace between cells: a single space would push the last tile of a row onto the next line.
    (ROOT / "README.md").write_text(
        f'<p align="center">{"".join(top)}</p>\n\n### Projects\n\n<p align="center">{"".join(grid)}</p>\n',
        encoding="utf-8")


if __name__ == "__main__":
    main()
