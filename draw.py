#!/usr/bin/env python3
"""Draw this profile: README.md and every picture in assets/. Standard library only.

    python3 draw.py            # regenerate
    python3 draw.py --check    # fail if anything is out of date
"""
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ACTIVITY = json.loads((ROOT / "activity.json").read_text(encoding="utf-8"))
ICONS = json.loads((ROOT / "icons.json").read_text(encoding="utf-8"))["paths"]
COLORS = {"go": "#00ADD8", "python": "#3776AB", "typescript": "#3178C6",
          "postgresql": "#4169E1", "docker": "#6172FF"}
TAGLINE = "Backend services in Go and Rust. Hands-on RAG."
OWNER = "https://github.com/AJackTi/"
SANS = 'system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'

THEMES = {
    "light": {"ink": "#1f2328", "soft": "#59636e", "mark": "#ffe45c", "marked": "#1c2430", "rule": "#d1d9e0",
              "private": "#2da44e", "public": "#8c959f"},
    "dark": {"ink": "#f0f6fc", "soft": "#9198a1", "mark": "#f2d43d", "marked": "#14181f", "rule": "#3d444d",
             "private": "#2ea043", "public": "#6e7681"},
}


def svg(theme, width, height, title, body):
    c = THEMES[theme]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="t">
<title id="t">{escape(title)}</title>
<style>text{{font-family:{SANS};fill:{c["ink"]}}} .b{{font-weight:600}} .s{{fill:{c["soft"]}}} .k{{fill:{c["marked"]};font-weight:700}}</style>
{body}
</svg>
'''


def icon(c, name, x, y, size):
    """A logo in its brand colour, or in the text colour when the brand colour is black."""
    fill = COLORS.get(name, c["ink"])
    return f'<path transform="translate({x} {y}) scale({size / 24:g})" fill="{fill}" d="{ICONS[name]}"/>'


def frame(c, width, height):
    return f'<rect x=".5" y=".5" width="{width - 1}" height="{height - 1}" rx="6" fill="none" stroke="{c["rule"]}"/>'


def banner(theme):
    c = THEMES[theme]
    return svg(theme, 400, 84, "AJackTi. " + TAGLINE,
               f'<rect x="0" y="4" width="152" height="42" rx="4" fill="{c["mark"]}"/>'
               '<text x="8" y="37" class="k" font-size="36" textLength="136" lengthAdjust="spacingAndGlyphs">AJackTi</text>'
               f'<text x="0" y="74" class="s" font-size="16">{escape(TAGLINE)}</text>')


TOOLS = [("go", "Go"), ("rust", "Rust"), ("python", "Python"), ("typescript", "TypeScript"),
         ("postgresql", "PostgreSQL"), ("kafka", "Kafka"), ("docker", "Docker"), ("langchain", "LangChain")]


def tools(theme):
    c = THEMES[theme]
    body = "".join(icon(c, name, 8 + n * 51, 30, 26) for n, (name, _) in enumerate(TOOLS))
    return svg(theme, 400, 84, "Tools: " + ", ".join(label for _, label in TOOLS), body)


CARDS = [  # repository, icon, title, caption
    ("production-rag-example", "python", "Production RAG", "Rerank, evaluate, guard"),
    ("rust-clean-api-template", "rust", "Rust API template", "Axum, SQLx, OpenAPI"),
    ("go-clean-architecture", "go", "Go service template", "PostgreSQL, clean layers"),
    ("agent-harness", "python", "Agent harness", "Rules and checks for agents"),
    ("rust-proto-template", "rust", "Rust gRPC template", "Protobuf, no protoc"),
    ("go-kafka", "kafka", "Go and Kafka", "Commands become events"),
]


def card(theme, name, title, caption):
    c = THEMES[theme]
    return svg(theme, 272, 72, f"{title}: {caption}",
               frame(c, 272, 72) + icon(c, name, 16, 23, 26)
               + f'<text x="58" y="32" class="b" font-size="15">{escape(title)}</text>'
               f'<text x="58" y="53" class="s" font-size="13">{escape(caption)}</text>')


STATIONS = [  # repository, name, kind
    ("langchain-rag-example", "LangChain", "Core"), ("langgraph-rag-example", "LangGraph", "Agentic"),
    ("flowise-rag-example", "Flowise", "Visual"), ("anythingllm-rag-example", "AnythingLLM", "Workspace"),
    ("pathway-rag-example", "Pathway", "Live files"), ("privategpt-rag-example", "PrivateGPT", "Offline"),
    ("dify-rag-example", "Dify", "Pipelines"), ("ragflow", "RAGFlow", "Complex PDFs"),
    ("production-rag-example", "Production", "Ship it")]


def stop(theme, n):
    """One stop on the RAG line. Nine of them sit side by side, or three to a row on a phone."""
    c = THEMES[theme]
    _, name, kind = STATIONS[n]
    last = n == len(STATIONS) - 1
    return svg(theme, 92, 72, f"{n + 1}. {name}: {kind}",
               f'<path d="M{46 if n == 0 else 0} 18H{46 if last else 92}" stroke="{c["rule"]}" stroke-width="3"/>'
               f'<circle cx="46" cy="18" r="13" fill="{c["mark"]}"/>'
               f'<text x="46" y="23" text-anchor="middle" class="k" font-size="14">{n + 1}</text>'
               f'<text x="46" y="50" text-anchor="middle" class="b" font-size="13">{name}</text>'
               f'<text x="46" y="67" text-anchor="middle" class="s" font-size="12">{kind}</text>')


def counts(kind):
    """Commits per language for each year, "public" or "private"."""
    return ACTIVITY["commits"][kind]


def key(c, x, y):
    """Which colour is public and which is private."""
    return "".join(f'<rect x="{x + dx}" y="{y - 9}" width="10" height="10" rx="2" fill="{c[kind]}"/>'
                   f'<text x="{x + dx + 15}" y="{y}" class="s" font-size="12">{kind.title()}</text>'
                   for kind, dx in (("private", 0), ("public", 68)))


def languages(theme):
    """Commits per language over all years: the six largest."""
    c = THEMES[theme]
    names = set(counts("public")) | set(counts("private"))
    top = sorted(((sum(counts("private").get(k, [])), sum(counts("public").get(k, [])), k) for k in names),
                 key=lambda t: -(t[0] + t[1]))[:6]
    peak = top[0][0] + top[0][1]
    out = [frame(c, 410, 196), '<text x="16" y="28" class="b" font-size="14">Commits by language</text>', key(c, 270, 28)]
    for i, (private, public, name) in enumerate(top):
        y, wide = 46 + i * 24, 220 / peak
        out.append(f'<text x="16" y="{y + 12}" font-size="13">{escape(name)}</text>'
                   f'<rect x="108" y="{y + 2}" width="{private * wide:.1f}" height="12" fill="{c["private"]}"/>'
                   f'<rect x="{108 + private * wide:.1f}" y="{y + 2}" width="{public * wide:.1f}" height="12" fill="{c["public"]}"/>'
                   f'<text x="{116 + (private + public) * wide:.1f}" y="{y + 12}" class="s" font-size="13">{private + public:,}</text>')
    title = "Commits by language: " + ", ".join(f"{k} {p + q:,} ({p:,} private)" for p, q, k in top)
    return svg(theme, 410, 196, title, "\n".join(out))


def years(theme):
    """Commits per year over all languages."""
    c = THEMES[theme]
    totals = [[sum(v) for v in zip(*counts(kind).values())] for kind in ("private", "public")]
    peak = max(map(sum, zip(*totals)))
    out = [frame(c, 410, 196), '<text x="16" y="28" class="b" font-size="14">Commits by year</text>', key(c, 270, 28),
           f'<path d="M16 168H394" stroke="{c["rule"]}"/>']
    for j, (year, private, public) in enumerate(zip(ACTIVITY["years"], *totals)):
        x, high = 35 + j * 38, 104 / peak
        a, b = private * high, max(public * high, 1.5)
        out.append(f'<rect x="{x - 11}" y="{168 - a:.1f}" width="22" height="{a:.1f}" fill="{c["private"]}"/>'
                   f'<rect x="{x - 11}" y="{168 - a - b:.1f}" width="22" height="{b:.1f}" fill="{c["public"]}"/>'
                   f'<text x="{x}" y="{163 - a - b:.1f}" class="s" font-size="12" text-anchor="middle">{private + public:,}</text>'
                   f'<text x="{x}" y="185" class="s" font-size="12" text-anchor="middle">{year}</text>')
    title = "Commits by year: " + ", ".join(f"{y} {p + q:,} ({p:,} private)" for y, p, q in zip(ACTIVITY["years"], *totals))
    return svg(theme, 410, 196, title, "\n".join(out))


def picture(name, alt, width):
    """Fixed pixel widths, so pictures keep their size on a desktop and wrap on a phone."""
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">'
            f'<img src="./assets/{name}-light.svg" alt="{escape(alt)}" width="{width}"></picture>')


def link(repo, inner):
    return f'<a href="{OWNER}{repo}">{inner}</a>'


def readme():
    cards = "\n".join(link(repo, picture(repo, f"{title}: {caption}", 272)) for repo, _, title, caption in CARDS)
    # No spaces between stops, so that the line through them is unbroken.
    stops = "".join(link(repo, picture(f"stop-{n + 1}", f"{n + 1}. {name}: {kind}", 92))
                    for n, (repo, name, kind) in enumerate(STATIONS))
    return f'''<!-- Generated by draw.py. Edit that file or activity.json, then run: python3 draw.py -->
<p>
{picture("banner", "AJackTi. " + TAGLINE, 400)}
{picture("tools", "Tools: " + ", ".join(label for _, label in TOOLS), 400)}
</p>

I build backend services and share the parts others can reuse: tested templates for Go and Rust, and RAG labs that run offline.

<a href="https://www.linkedin.com/in/ajackti/">LinkedIn</a> · <a href="https://leetcode.com/AJackTi/">LeetCode</a>

### Projects

<p>
{cards}
</p>

### Learn RAG in 9 stops

<p>{stops}</p>

Start with the {link("rag-mastery-roadmap", "roadmap")}, in English and Vietnamese.

### Activity

<p>
{picture("languages", "Commits by language, public and private", 410)}
{picture("years", "Commits by year, public and private", 410)}
</p>

<sub>My commits in public and private repositories, forks excluded, by each repository's main language. Counted on {ACTIVITY["as_of"]}.</sub>
'''


def outputs():
    files = {"README.md": readme()}
    for theme in THEMES:
        for name, draw in (("banner", banner), ("tools", tools), ("languages", languages), ("years", years)):
            files[f"assets/{name}-{theme}.svg"] = draw(theme)
        for repo, *rest in CARDS:
            files[f"assets/{repo}-{theme}.svg"] = card(theme, *rest)
        for n in range(len(STATIONS)):
            files[f"assets/stop-{n + 1}-{theme}.svg"] = stop(theme, n)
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
