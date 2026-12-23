"""Draw every picture on the profile except the game board (see game.py).

Runs daily in GitHub Actions. The snake uses real commits from the GitHub API; the rest comes from
profile.json. If GitHub cannot be reached the script stops before writing, so the old pictures stay up.
Standard library only.
"""
import json
import math
import os
import random
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone

from svg import DIM, GOLD, HOT, INK, MAGMA, PANEL, ROOT, document, heading, save, text

CONFIG = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
USER = CONFIG["user"]
API = os.environ.get("GITHUB_API_URL", "https://api.github.com")


# ---------- GitHub ----------

def api_pages(path):
    items, page = [], 1
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "profile-cards"}
    if token := os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {token}"
    while True:
        url = f"{API}{path}&per_page=100&page={page}"
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as res:
            batch = json.load(res)
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def commits_per_day(since):
    """Commits by USER to their public, non-fork repositories, counted by day."""
    days = Counter()
    for repo in api_pages(f"/users/{USER}/repos?sort=pushed"):
        if repo["fork"] or repo["private"] or repo["name"] in CONFIG["hide"]:
            continue
        try:
            commits = api_pages(f"/repos/{USER}/{repo['name']}/commits?author={USER}&since={since}T00:00:00Z")
        except urllib.error.HTTPError as err:
            if err.code == 409:  # empty repository
                continue
            raise
        for c in commits:
            days[datetime.fromisoformat(c["commit"]["author"]["date"].replace("Z", "+00:00")).date()] += 1
    return days


# ---------- Banner ----------

def banner():
    """The name over a moving spectrogram, with lines that type themselves."""
    rng = random.Random(4)
    w, h, size = 846, 320, 18
    cols, rows = w // size, 8
    cells = []
    for c in range(cols):
        beat = 0.5 + 0.5 * math.sin(c * 0.55) * math.cos(c * 0.21 + 1)
        for r in range(rows):  # r = 0 is the lowest, loudest band
            level = beat * 1.25 - r * 0.13 + rng.random() * 0.28
            if level < 0.12:
                continue
            color = MAGMA[min(7, max(0, int(level * 7)))]
            cells.append(
                f'<rect class="c" x="{c * size + 1}" y="{h - (r + 1) * size + 1}" width="{size - 2}" height="{size - 2}" '
                f'rx="3" fill="{color}" style="animation-duration:{1.6 + r * 0.22:.2f}s;'
                f'animation-delay:-{(c * 0.17 + rng.random() * 0.5):.2f}s"/>')
    css = (
        ".c{animation:b ease-in-out infinite alternate}@keyframes b{from{opacity:1}to{opacity:.22}}"
        f".p{{animation:p 7s linear infinite}}@keyframes p{{from{{transform:translateX(-140px)}}to{{transform:translateX({w}px)}}}}"
    )
    body = "".join(cells)
    body += (
        f'<defs><linearGradient id="g"><stop offset="0" stop-color="{INK}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{INK}" stop-opacity=".38"/></linearGradient>'
        f'<linearGradient id="n"><stop offset="0" stop-color="{INK}"/><stop offset=".55" stop-color="{GOLD}"/>'
        f'<stop offset="1" stop-color="{HOT}"/></linearGradient></defs>'
        f'<g class="p"><rect y="{h - rows * size}" width="140" height="{rows * size}" fill="url(#g)"/>'
        f'<rect x="138" y="{h - rows * size}" width="2" height="{rows * size}" fill="{INK}"/></g>'
    )
    # The gradient runs across the whole name, so the letters are a mask over one rectangle.
    body += f'<mask id="name">{heading(40, 84, CONFIG["name"], 50, "#fff")}</mask>'
    body += '<rect x="40" y="30" width="470" height="70" fill="url(#n)" mask="url(#name)"/>'
    body += typed_lines(41, 124, CONFIG["typed"], 21)
    body += text(41, 156, CONFIG["tagline"], 16, DIM)
    return document(w, h, f'{CONFIG["name"]}. {" ".join(CONFIG["typed"])} {CONFIG["tagline"]}', body, css)


def typed_lines(x, y, lines, size):
    """Type each line, hold it, then move to the next. SMIL works inside images, scripts do not."""
    char, slot, out = size * 0.6, 4.2, ""
    total = slot * len(lines)
    for i, line in enumerate(lines):
        n, start = len(line), i * slot / total
        width = n * char
        times, widths = [0.0], [0]
        for k in range(1, n + 1):
            times.append(start + (k * 0.05) / total)
            widths.append(k * char)
        times.append(min(start + (slot - 0.15) / total, 0.9999))
        widths.append(0)
        kt, vals = ";".join(f"{t:.4f}" for t in times), ";".join(f"{v:.1f}" for v in widths)
        carets = ";".join(f"{x + v:.1f}" for v in widths)
        shown = f"{start:.4f};{times[-1]:.4f}" if i else f"0;{times[-1]:.4f}"
        opacity = ('values="1;0" keyTimes="' + shown + '"' if i == 0 else 'values="0;1;0" keyTimes="0;' + shown + '"')
        out += (
            f'<clipPath id="t{i}"><rect x="{x}" y="{y - size}" height="{size * 1.5}" width="{width if i == 0 else 0:.1f}">'
            f'<animate attributeName="width" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vals}"/>'
            f'</rect></clipPath><g clip-path="url(#t{i})">'
            + text(x, y, line, size, INK, "m", f'textLength="{width:.1f}" lengthAdjust="spacingAndGlyphs"')
            + f'</g><rect x="{x}" y="{y - size + 3}" width="3" height="{size + 2}" fill="{HOT}" opacity="0">'
            f'<animate attributeName="x" dur="{total}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{carets}"/>'
            f'<animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" calcMode="discrete" {opacity}/></rect>'
        )
    return out


# ---------- Project cards ----------

def art_equalizer(rng):
    css = ".e{transform-origin:0 92px;animation:e ease-in-out infinite alternate}@keyframes e{from{transform:scaleY(.15)}to{transform:scaleY(1)}}"
    bars = "".join(
        f'<rect class="e" x="{250 + i * 12}" y="{92 - h}" width="8" height="{h}" rx="2" fill="{MAGMA[2 + i % 6]}" '
        f'style="animation-duration:{0.45 + rng.random() * 0.6:.2f}s;animation-delay:-{rng.random():.2f}s"/>'
        for i, h in enumerate(rng.randint(26, 66) for _ in range(12)))
    return css, bars


def art_climb(rng):
    css = (".l{stroke-dasharray:190;animation:l 4s ease-out infinite}@keyframes l{from{stroke-dashoffset:190}45%,to{stroke-dashoffset:0}}"
           ".o{animation:o 4s infinite}@keyframes o{0%,40%{opacity:0}50%,100%{opacity:1}}")
    return css, (
        f'<path d="M250 88H392" stroke="{MAGMA[1]}" stroke-width="2" stroke-dasharray="4 5"/>'
        f'<path class="l" d="M252 84C300 82 318 44 386 34" fill="none" stroke="{HOT}" stroke-width="5" stroke-linecap="round"/>'
        f'<circle cx="252" cy="84" r="6" fill="{MAGMA[3]}"/><circle class="o" cx="386" cy="34" r="8" fill="{MAGMA[7]}"/>')


def art_sessions(rng):
    css = ".q{animation:q 3s ease-in-out infinite}@keyframes q{0%,100%{opacity:.25}50%{opacity:1}}"
    dots = ""
    for i in range(46):
        x = rng.random()
        y = 90 - x * 48 - rng.gauss(0, 7)
        dots += (f'<circle class="q" cx="{250 + x * 140:.0f}" cy="{min(94, max(24, y)):.0f}" r="{2.5 + rng.random() * 2.5:.1f}" '
                 f'fill="{MAGMA[min(7, 2 + int(x * 6))]}" style="animation-delay:-{rng.random() * 3:.2f}s"/>')
    return css, dots


def art_scan(rng):
    css = (".v{animation:v 3.6s ease-in-out infinite alternate}@keyframes v{from{transform:translateY(0)}to{transform:translateY(60px)}}"
           ".x{animation:x 3.6s infinite alternate}@keyframes x{0%,55%{fill:#b9aecb}70%,100%{fill:#fb8761}}")
    return css, (
        text(272, 44, "(a + b)\u00b2", 17, DIM, "m") + text(272, 72, "= a\u00b2 + b\u00b2", 17, DIM, "m x")
        + f'<g class="v"><rect x="256" y="26" width="136" height="3" rx="1.5" fill="{HOT}"/>'
          f'<rect x="256" y="29" width="136" height="12" fill="{HOT}" opacity=".16"/></g>')


ART = {"equalizer": art_equalizer, "climb": art_climb, "sessions": art_sessions, "scan": art_scan}


def project_card(p):
    css, art = ART[p["art"]](random.Random(3))
    css += (f".k{{stroke-dasharray:150 1100;animation:k 6s linear infinite}}"
            "@keyframes k{from{stroke-dashoffset:1250}to{stroke-dashoffset:0}}")
    body = art
    body += heading(26, 48, p["title"], 17) + heading(26, 100, p["metric"], 38, GOLD)
    body += text(26, 125, p["label"], 15, HOT, extra='font-weight="600"')
    for i, line in enumerate(p["lines"]):
        body += text(26, 158 + i * 22, line, 16, DIM)
    body += f'<rect x="1.5" y="1.5" width="411" height="197" rx="17" fill="none" stroke="{MAGMA[1]}" stroke-width="3"/>'
    body += f'<rect class="k" x="1.5" y="1.5" width="411" height="197" rx="17" fill="none" stroke="{HOT}" stroke-width="3"/>'
    return document(414, 200, f'{p["title"]}: {p["metric"]} {p["label"]}. {" ".join(p["lines"])}', body, css)


# ---------- Snake ----------

def snake(days, today):
    """A snake that eats the last year of commits, always heading for the nearest one."""
    size, left, top = 14, 32, 62
    first = today - timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)  # Sunday, 52 weeks back
    grid = {}
    for i in range((today - first).days + 1):
        grid[(i // 7, i % 7)] = days.get(first + timedelta(days=i), 0)
    food = {cell for cell, n in grid.items() if n}
    total = sum(grid.values())

    pos, path, eaten = (-3, 3), [(-3, 3)], {}
    while food:
        goal = min(food, key=lambda c: (abs(c[0] - pos[0]) + abs(c[1] - pos[1]), c))
        while pos != goal:
            dx, dy = goal[0] - pos[0], goal[1] - pos[1]
            pos = (pos[0] + (dx > 0) - (dx < 0), pos[1]) if dx else (pos[0], pos[1] + (dy > 0) - (dy < 0))
            path.append(pos)
            if pos in food:
                food.discard(pos)
                eaten[pos] = len(path) - 1
    while pos[0] < 56:
        pos = (pos[0] + 1, pos[1])
        path.append(pos)

    steps = len(path) - 1
    dur = round(max(steps * 0.14, 8), 1)
    top_count = max(list(grid.values()) + [1])
    body = heading(32, 38, f"{total} commits in the last 12 months", 17)
    for (c, r), n in grid.items():
        x, y = left + c * (size + 1), top + r * (size + 1)
        body += f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{PANEL}"/>'
        if n:
            color = MAGMA[3 + min(4, int(4 * math.log1p(n) / math.log1p(top_count)))]
            at = eaten[(c, r)] / steps
            body += (f'<rect x="{x}" y="{y}" width="12" height="12" rx="3" fill="{color}"><animate attributeName="opacity" '
                     f'dur="{dur}s" repeatCount="indefinite" calcMode="discrete" keyTimes="0;{at:.4f}" values="1;0"/></rect>')
    route = "M" + "L".join(f"{left + c * (size + 1) + 6} {top + r * (size + 1) + 6}" for c, r in path)
    body += f'<path id="route" d="{route}" fill="none"/>'
    for k in range(6, -1, -1):  # tail first, so the head is on top
        s = 14 - k
        lag = k * dur / steps * 0.95
        body += (f'<g transform="translate(-60 -60)"><rect x="{60 - s / 2}" y="{60 - s / 2}" width="{s}" height="{s}" rx="4" '
                 f'fill="{INK if k == 0 else MAGMA[7 - min(k, 5) // 2]}">'
                 f'<animateMotion dur="{dur}s" repeatCount="indefinite" begin="-{(dur - lag) % dur:.2f}s">'
                 f'<mpath href="#route"/></animateMotion></rect></g>')
    return document(846, 190, f"A snake eating {total} commits from the last 12 months", body)


# ---------- Tech tiles and buttons ----------

def tech():
    icons = json.loads((ROOT / "assets" / "icons.json").read_text(encoding="utf-8"))
    css = ".f{animation:f 3.2s ease-in-out infinite alternate}@keyframes f{from{transform:translateY(5px)}to{transform:translateY(-5px)}}"
    body = ""
    for i, icon in enumerate(icons):
        x, y = 25 + (i % 7) * 115, 20 + (i // 7) * 118
        color = MAGMA[4 + (i * 3) % 4]
        body += (
            f'<g class="f" style="animation-delay:-{(i % 7) * 0.45 + (i // 7) * 0.9:.2f}s"><rect x="{x}" y="{y}" width="106" height="102" rx="16" fill="{PANEL}"/>'
            f'<path transform="translate({x + 33} {y + 18}) scale(1.67)" fill="{color}" d="{icon["path"]}"/>'
            + text(x + 53, y + 84, icon["name"], 13.5, INK, extra='text-anchor="middle"') + "</g>")
    return document(846, 258, "Tools: " + ", ".join(i["name"] for i in icons), body, css)


def button(label):
    css = ".h{animation:h 3.5s ease-in-out infinite}@keyframes h{0%,60%{transform:translateX(-90px)}100%{transform:translateX(230px)}}"
    body = (f'<rect x="1.5" y="1.5" width="197" height="45" rx="23" fill="{PANEL}" stroke="{HOT}" stroke-width="2"/>'
            f'<g class="h"><path d="M20 0H60L40 48H0Z" fill="{HOT}" opacity=".28"/></g>'
            + heading(100, 29, label, 14, center=True))
    return document(200, 48, label, body, css, radius=24)


def main():
    today = datetime.now(timezone.utc).date()
    days = commits_per_day(today - timedelta(days=371))
    files = {"banner": banner(), "snake": snake(days, today), "tech": tech()}
    files |= {p["slug"]: project_card(p) for p in CONFIG["projects"]}
    files |= {"button-" + b.lower().replace(" ", "-"): button(b) for b in CONFIG["buttons"]}
    for name, content in files.items():
        save(f"cards/{name}.svg", content)
    print(f"Drew {len(files)} pictures from {sum(days.values())} commits.")


if __name__ == "__main__":
    main()
