#!/usr/bin/env python3
"""Draw this profile: README.md and every picture in assets/. Standard library only.

    python3 draw.py            # regenerate
    python3 draw.py --check    # fail if anything is out of date
"""
import json
import math
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ACTIVITY = json.loads((ROOT / "activity.json").read_text(encoding="utf-8"))
OWNER = "https://github.com/AJackTi/"
SANS = 'system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'

THEMES = {
    "light": {"ink": "#1c2430", "soft": "#5b6675", "mark": "#ffe45c", "marked": "#1c2430",
              "rule": "#cfd6de", "panel": "#f4f6f8", "fill": "#dde3e9"},
    "dark": {"ink": "#eef1f5", "soft": "#97a3b2", "mark": "#f2d43d", "marked": "#14181f",
             "rule": "#39424e", "panel": "#161b22", "fill": "#2d3540"},
}


def svg(theme, width, height, title, body, css=""):
    c = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">{escape(title)}</title>
<style>
text{{font-family:{SANS};fill:{c["ink"]}}} .b{{font-weight:700}} .s{{fill:{c["soft"]}}} .k{{fill:{c["marked"]};font-weight:700}}
.sweep{{transform-box:fill-box;transform-origin:left;animation:sweep .5s ease-out backwards}}
@keyframes sweep{{from{{transform:scaleX(0)}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{body}
</svg>
'''


def bar(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{min(h / 2, 6):g}" fill="{fill}" {extra}/>'


def banner(theme):
    """The name on the left; a page being searched, with the cited lines marked, on the right."""
    c = THEMES[theme]
    out = [f'<rect x="-4" y="60" width="362" height="92" rx="6" fill="{c["mark"]}" class="sweep"/>',
           '<text x="10" y="134" class="k" font-size="92" textLength="334" lengthAdjust="spacingAndGlyphs">AJackTi</text>',
           '<text x="0" y="214" class="b" font-size="42">Go. Rust. RAG.</text>']
    lines = [(300, 0), (250, 0), (300, 1), (210, 0), (290, 0), (315, 2), (240, 0), (270, 3)]
    out.append(f'<rect x="452" y="12" width="384" height="252" rx="12" fill="{c["panel"]}" stroke="{c["rule"]}" stroke-width="2"/>')
    for n, (w, hit) in enumerate(lines):
        y = 36 + n * 27
        if hit:
            out.append(bar(474, y - 4, w, 20, c["mark"], f'class="sweep" style="animation-delay:{hit * .5:.1f}s"'))
            out.append(f'<text x="{474 + w + 8}" y="{y + 12}" class="s b" font-size="20">[{hit}]</text>')
        else:
            out.append(bar(474, y, w * .86, 12, c["fill"]))
    return svg(theme, 840, 276, "AJackTi. Go, Rust and RAG.", "\n".join(out))


# Each picture is drawn in a 410 x 150 box.
def art_rerank(c):
    before, after = [120, 70, 150, 95], [150, 120, 95, 70]
    out = []
    for i in range(4):
        y = 22 + i * 30
        out.append(bar(28, y, before[i], 18, c["mark"] if before[i] == 150 else c["fill"]))
        out.append(bar(236, y, after[i], 18, c["mark"] if i == 0 else c["fill"]))
        j = after.index(before[i])
        out.append(f'<path d="M{34 + before[i]} {y + 9}C205 {y + 9} 205 {31 + j * 30} 230 {31 + j * 30}" fill="none" '
                   f'stroke="{c["ink"] if j == 0 else c["rule"]}" stroke-width="{3 if j == 0 else 2}"/>')
    return "".join(out)


def art_layers(c):
    out = []
    for n, fill in enumerate([c["fill"], c["rule"], c["mark"]]):
        r = 68 - n * 23
        pts = " ".join(f"{205 + r * 1.5 * math.cos(math.radians(a)):.1f},{77 + r * math.sin(math.radians(a)):.1f}"
                       for a in range(0, 360, 60))
        out.append(f'<polygon points="{pts}" fill="{fill}" stroke="{c["panel"]}" stroke-width="4"/>')
    return "".join(out)


def art_stream(c):
    out = [f'<rect x="{x}" y="34" width="86" height="86" rx="12" fill="{c["fill"]}"/>' for x in (28, 296)]
    for y, a, b in ((60, 126, 284), (94, 284, 126)):
        d = 1 if b > a else -1
        out.append(f'<path d="M{a} {y}H{b}M{b - 11 * d} {y - 9}L{b} {y}L{b - 11 * d} {y + 9}" fill="none" stroke="{c["ink"]}" stroke-width="3"/>')
        out.append(f'<circle cx="{205 - 34 * d}" cy="{y}" r="9" fill="{c["mark"]}" stroke="{c["ink"]}" stroke-width="2" class="{"go" if d > 0 else "back"}"/>')
    return "".join(out)


def art_rings(c):
    rings = [(66, c["fill"]), (44, c["rule"]), (22, c["mark"])]
    out = [f'<circle cx="205" cy="77" r="{r}" fill="{f}" stroke="{c["panel"]}" stroke-width="4"/>' for r, f in rings]
    out += [f'<path d="M{a} 77H{b}M{b - 10 * d} 68L{b} 77L{b - 10 * d} 86" fill="none" stroke="{c["ink"]}" stroke-width="3"/>'
            for a, b, d in ((60, 172, 1), (350, 238, -1))]
    return "".join(out)


def art_log(c):
    out = []
    for row, count in enumerate((7, 5, 6)):
        y = 20 + row * 40
        out.append(f'<path d="M28 {y + 15}H382" stroke="{c["rule"]}" stroke-width="2"/>')
        for i in range(count):
            last = i == count - 1
            out.append(f'<rect x="{28 + i * 50}" y="{y}" width="42" height="30" rx="5" fill="{c["mark"] if last else c["fill"]}"'
                       + (f' class="pop" style="animation-delay:{row * .5}s"' if last else "") + "/>")
    return "".join(out)


def art_checks(c):
    out = []
    for i, w in enumerate((220, 160, 190)):
        y = 20 + i * 42
        out.append(f'<rect x="60" y="{y}" width="32" height="32" rx="7" fill="{c["mark"]}"/>'
                   f'<path d="M68 {y + 16}L74 {y + 23}L85 {y + 9}" fill="none" stroke="{c["marked"]}" stroke-width="4" '
                   f'stroke-linecap="round" stroke-linejoin="round"/>' + bar(108, y + 9, w, 14, c["fill"]))
    return "".join(out)


MOTION = """.go{animation:go 2.4s ease-in-out infinite} .back{animation:back 2.4s ease-in-out infinite}
.pop{animation:pop .6s ease-out backwards}
@keyframes go{from{transform:translateX(-34px)}to{transform:translateX(92px)}}
@keyframes back{from{transform:translateX(34px)}to{transform:translateX(-92px)}}
@keyframes pop{from{transform:translateX(60px)}}"""

CARDS = [  # repository, title, caption, picture
    ("production-rag-example", "Production RAG", "Rerank, evaluate, guard", art_rerank),
    ("agent-harness", "Agent harness", "Rules and checks for agents", art_checks),
    ("rust-clean-api-template", "Rust API template", "Axum, SQLx, OpenAPI", art_layers),
    ("rust-proto-template", "Rust gRPC template", "Protobuf, no protoc", art_stream),
    ("go-clean-architecture", "Go service template", "PostgreSQL, clean layers", art_rings),
    ("go-kafka", "Go and Kafka", "Commands become events", art_log),
]


def card(theme, title, caption, picture):
    c = THEMES[theme]
    return svg(theme, 410, 250, f"{title}: {caption}",
               f'<rect x="1" y="1" width="408" height="248" rx="14" fill="{c["panel"]}" stroke="{c["rule"]}" stroke-width="2"/>'
               f'<g transform="translate(0 6)">{picture(c)}</g>'
               f'<text x="28" y="196" class="b" font-size="33">{escape(title)}</text>'
               f'<text x="28" y="228" class="s" font-size="23">{escape(caption)}</text>', MOTION)


STATIONS = [("LangChain", "Core"), ("LangGraph", "Agentic"), ("Flowise", "Visual"),
            ("AnythingLLM", "Workspace"), ("Pathway", "Live files"), ("PrivateGPT", "Offline"),
            ("Dify", "Pipelines"), ("RAGFlow", "Complex PDFs"), ("Production", "Ship it")]


def roadmap(theme):
    """Nine stations on one line that turns back at the end of each row."""
    c = THEMES[theme]
    xs, ys = (130, 420, 710), (96, 236, 376)
    out = ['<text x="0" y="30" class="b" font-size="30">Learn RAG in 9 stops</text>',
           f'<path d="M130 96H762A70 70 0 0 1 762 236H78A70 70 0 0 0 78 376H710" fill="none" stroke="{c["rule"]}" stroke-width="10"/>']
    for n, (name, kind) in enumerate(STATIONS):
        row, col = divmod(n, 3)
        x, y = xs[2 - col if row % 2 else col], ys[row]
        last = n == len(STATIONS) - 1
        out.append(f'<circle cx="{x}" cy="{y}" r="25" fill="{c["mark"] if last else c["panel"]}" stroke="{c["ink"]}" stroke-width="4"/>'
                   f'<text x="{x}" y="{y + 9}" text-anchor="middle" class="{"k" if last else "b"}" font-size="25">{n + 1}</text>'
                   f'<text x="{x}" y="{y + 56}" text-anchor="middle" class="b" font-size="27">{name}</text>'
                   f'<text x="{x}" y="{y + 83}" text-anchor="middle" class="s" font-size="22">{kind}</text>')
    title = "RAG roadmap in nine stops: " + ", ".join(f"{n} {k}" for n, k in STATIONS)
    return svg(theme, 840, 490, title, "\n".join(out))


def languages(theme):
    """Commits per language and year. Dot area follows the count, with a minimum size."""
    c = THEMES[theme]
    years, rows = ACTIVITY["years"], ACTIVITY["commits"]
    peak = max(max(v) for v in rows.values())
    x0, dx, y0, dy = 178, 62, 92, 56
    out = [f'<text x="0" y="30" class="b" font-size="30">Commits by language</text>']
    out += [f'<text x="{x0 + j * dx}" y="{y0 - 14}" class="s" font-size="20" text-anchor="middle">{year}</text>'
            for j, year in enumerate(years)]
    for i, (name, counts) in enumerate(rows.items()):
        y = y0 + 24 + i * dy
        out.append(f'<path d="M{x0 - 26} {y}H{x0 + (len(years) - 1) * dx}" stroke="{c["rule"]}"/>'
                   f'<text x="0" y="{y + 8}" class="b" font-size="23">{escape(name)}</text>')
        for j, n in enumerate(counts):
            if n:
                now = j == len(years) - 1
                out.append(f'<circle cx="{x0 + j * dx}" cy="{y}" r="{max(4, 26 * math.sqrt(n / peak)):.1f}" '
                           f'fill="{c["mark"] if now else c["soft"]}"' + (f' stroke="{c["ink"]}" stroke-width="2"' if now else "") + "/>")
        if counts[-1]:
            out.append(f'<text x="{x0 + (len(years) - 1) * dx + 36}" y="{y + 8}" class="b" font-size="23">{counts[-1]}</text>')
    title = "Commits by language and year. " + "; ".join(
        f"{k}: " + ", ".join(f"{y} {n}" for y, n in zip(years, v) if n) for k, v in rows.items())
    return svg(theme, 840, y0 + 24 + len(rows) * dy, title, "\n".join(out))


def picture(name, alt, width="100%"):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">'
            f'<img src="./assets/{name}-light.svg" alt="{escape(alt)}" width="{width}"></picture>')


def link(repo, inner):
    return f'<a href="{OWNER}{repo}">{inner}</a>'


def readme():
    cards = "\n".join(link(repo, picture(repo, f"{title}: {caption}", "49%")) for repo, title, caption, _ in CARDS)
    stops = ", ".join(name for name, _ in STATIONS)
    return f'''<!-- Generated by draw.py. Edit that file or activity.json, then run: python3 draw.py -->
{picture("banner", "AJackTi. Go, Rust and RAG.")}

<p align="center">
{cards}
</p>

{link("rag-mastery-roadmap", picture("roadmap", "Learn RAG in nine stops: " + stops))}

<br>

{picture("languages", "Commits by language and year, 2017 to " + str(ACTIVITY["years"][-1]))}

<sub>My commits in public repositories, forks excluded. Counted on {ACTIVITY["as_of"]}. <a href="./ask.py">Ask this profile a question</a></sub>
'''


def outputs():
    files = {"README.md": readme()}
    for theme in THEMES:
        for name, draw in (("banner", banner), ("roadmap", roadmap), ("languages", languages)):
            files[f"assets/{name}-{theme}.svg"] = draw(theme)
        for repo, title, caption, art in CARDS:
            files[f"assets/{repo}-{theme}.svg"] = card(theme, title, caption, art)
    return files


def main(argv):
    if argv not in ([], ["--check"]):
        print(__doc__)
        return 2
    stale = [n for n, t in outputs().items() if not (ROOT / n).exists() or (ROOT / n).read_text(encoding="utf-8") != t]
    if argv:
        if stale:
            print("Out of date, run python3 draw.py:", ", ".join(stale))
        return bool(stale)
    for name in stale:
        (ROOT / name).write_text(outputs()[name], encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
