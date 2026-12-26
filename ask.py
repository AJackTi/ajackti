#!/usr/bin/env python3
"""Ask this profile a question. Standard library only, no model, no network.

    python3 ask.py "Can I run RAG on private documents?"
    python3 ask.py --build    # regenerate README.md and assets/
    python3 ask.py --check    # fail if they are out of date

Retrieval is BM25 over sources.json. Answers are the retrieved passages,
word for word; each one is a short summary of the repository it cites. If the best passage covers too little of the question, there
is no answer.
"""
import json
import math
import re
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
SOURCES = DATA["sources"]
ACTIVITY = json.loads((ROOT / "activity.json").read_text(encoding="utf-8"))
OWNER = "https://github.com/AJackTi/"

STOP = set("""a an and any are as at be by can do does for from have how i in is it its me my
of on or run should so that like look the there they this to use using what when which with you your yours""".split())
K1, B = 1.5, 0.75
MAX_KEPT = 3        # passages per answer
CUTOFF = 0.5        # keep passages scoring at least this share of the best one
MIN_COVERAGE = 0.4  # share of question terms the best passage must contain


def stem(word):
    word = word.lower()
    for suffix in ("s", "ing", "ion", "e"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[: -len(suffix)]
    return word


def terms(text):
    return [stem(w) for w in re.findall(r"[A-Za-z0-9]+", text) if w.lower() not in STOP]


DOCS = [terms(s["repo"] + " " + s["text"]) for s in SOURCES]
AVG = sum(map(len, DOCS)) / len(DOCS)


def score(query, doc):
    total = 0.0
    for term in query:
        tf = doc.count(term)
        if tf:
            df = sum(term in d for d in DOCS)
            idf = math.log(1 + (len(DOCS) - df + 0.5) / (df + 0.5))
            total += idf * tf * (K1 + 1) / (tf + K1 * (1 - B + B * len(doc) / AVG))
    return total


def retrieve(question):
    """Return (ranked, kept): ranked is [(score, source index)], best first."""
    query = sorted(set(terms(question)))
    ranked = sorted(((score(query, d), i) for i, d in enumerate(DOCS)), key=lambda r: (-r[0], r[1]))
    best, top = ranked[0]
    if not query or sum(t in DOCS[top] for t in query) / len(query) < MIN_COVERAGE:
        return ranked, []
    return ranked, [r for r in ranked if r[0] >= best * CUTOFF][:MAX_KEPT]


REFUSAL = "Nothing in my sources supports that, so I won't claim it."


def wrap(text, width):
    lines = [""]
    for word in text.split():
        if lines[-1] and len(lines[-1]) + 1 + len(word) > width:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    return lines


THEMES = {
    "light": {"ink": "#1c2430", "soft": "#5b6675", "mark": "#ffe45c", "marked": "#1c2430", "rule": "#cfd6de"},
    "dark": {"ink": "#eef1f5", "soft": "#97a3b2", "mark": "#f2d43d", "marked": "#14181f", "rule": "#39424e"},
}


def hero(theme):
    c = THEMES[theme]
    question = DATA["hero"]
    query = set(terms(question))
    ranked, kept = retrieve(question)
    size, cw, left, width = 19, 11.4, 64, 840
    out, y, n = [], 168, 0
    for rank, (value, i) in enumerate(kept):
        src = SOURCES[i]
        out.append(f'<text x="0" y="{y}" class="n">[{rank + 1}]</text>'
                   f'<text x="{left}" y="{y}" class="r">{escape(src["repo"])}</text>'
                   f'<text x="{width}" y="{y}" class="s" text-anchor="end">{value:.2f}</text>')
        for line in wrap(src["text"], 66):
            y += 29
            for m in re.finditer(r"[A-Za-z0-9]+|[^A-Za-z0-9\s]+", line):
                word, x = m.group(), left + m.start() * cw
                w = len(word) * cw
                hit = word.lower() not in STOP and stem(word) in query
                if hit:
                    out.append(f'<rect x="{x - 4:.1f}" y="{y - 20}" width="{w + 8:.1f}" height="27" rx="3" '
                               f'class="m" style="animation-delay:{0.3 + n * 0.25:.2f}s"/>')
                    n += 1
                out.append(f'<text x="{x:.1f}" y="{y}" textLength="{w:.1f}" lengthAdjust="spacingAndGlyphs" '
                           f'class="{"p h" if hit else "p"}">{escape(word)}</text>')
        y += 50
    y -= 4
    note = f"{len(kept)} of {len(SOURCES)} sources kept. Scores are BM25, computed by ask.py."
    desc = " ".join(f'[{r + 1}] {SOURCES[i]["repo"]}: {SOURCES[i]["text"]}' for r, (_, i) in enumerate(kept))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {y + 40}" role="img" aria-labelledby="t d">
<title id="t">{escape(question)}</title>
<desc id="d">{escape(desc)}</desc>
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace;font-size:{size}px;fill:{c["ink"]}}}
.q{{font-family:Georgia,"Times New Roman","DejaVu Serif",serif;font-size:38px}}
.r{{font-weight:700}} .n,.s,.f{{fill:{c["soft"]}}} .f{{font-size:17px}}
.h{{fill:{c["marked"]}}}
.m{{fill:{c["mark"]};transform-box:fill-box;transform-origin:left;animation:sweep .35s ease-out backwards}}
@keyframes sweep{{from{{transform:scaleX(0)}}}}
@media (prefers-reduced-motion:reduce){{.m{{animation:none}}}}
</style>
<text x="0" y="28" class="f">You asked AJackTi</text>
<text x="0" y="82" class="q">{escape(question)}</text>
<path d="M0 116H{width}" stroke="{c["rule"]}" stroke-width="2"/>
{chr(10).join(out)}
<path d="M0 {y - 12}H{width}" stroke="{c["rule"]}" stroke-width="2"/>
<text x="0" y="{y + 22}" class="f">{escape(note)}</text>
</svg>
'''


MONO = 'font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,"DejaVu Sans Mono",monospace'


def languages(theme):
    """Commits per language and year. Dot area follows the count, with a minimum size."""
    c = THEMES[theme]
    years, rows = ACTIVITY["years"], ACTIVITY["commits"]
    peak = max(max(v) for v in rows.values())
    x0, dx, y0, dy = 178, 62, 84, 58
    out = [f'<text x="0" y="24" class="f">Commits by language, public repositories</text>']
    for j, year in enumerate(years):
        out.append(f'<text x="{x0 + j * dx}" y="{y0 - 20}" class="f" text-anchor="middle">{year}</text>')
    for i, (name, counts) in enumerate(rows.items()):
        y = y0 + 24 + i * dy
        out.append(f'<path d="M{x0 - 26} {y}H{x0 + (len(years) - 1) * dx}" stroke="{c["rule"]}"/>'
                   f'<text x="0" y="{y + 6}" class="r">{escape(name)}</text>')
        for j, n in enumerate(counts):
            if n:
                r = max(4, 26 * math.sqrt(n / peak))
                fill = c["mark"] if years[j] == years[-1] else c["soft"]
                edge = f' stroke="{c["ink"]}" stroke-width="2"' if years[j] == years[-1] else ""
                out.append(f'<circle cx="{x0 + j * dx}" cy="{y}" r="{r:.1f}" fill="{fill}"{edge}/>')
        out.append(f'<text x="{x0 + (len(years) - 1) * dx + 38}" y="{y + 6}" class="r">{counts[-1] or ""}</text>')
    height = y0 + 24 + len(rows) * dy + 14
    desc = "; ".join(f"{k}: " + ", ".join(f"{y} {n}" for y, n in zip(years, v) if n) for k, v in rows.items())
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {height}" role="img" aria-labelledby="t d">
<title id="t">Commits by language and year</title>
<desc id="d">{escape(desc)}</desc>
<style>text{{{MONO};font-size:18px;fill:{c["ink"]}}} .f{{fill:{c["soft"]};font-size:17px}} .r{{font-weight:700}}</style>
{chr(10).join(out)}
<text x="0" y="{height - 8}" class="f">Bigger dots mean more commits. Yellow is {years[-1]}, with its count beside it.</text>
</svg>
'''


def terminal():
    """A recorded run of production-rag-example, shortened to two of its five steps."""
    out, y = [], 78
    for line in DATA["terminal"]:
        kind = "k" if line.startswith("$") else "g" if line.startswith("===") else "h" if line.startswith("!") else "p"
        for part in wrap(line.lstrip("!"), 74):
            if kind == "h":
                out.append(f'<rect x="28" y="{y - 19}" width="{len(part) * 10.2 + 8:.1f}" height="26" rx="3" fill="#f2d43d"/>')
            out.append(f'<text x="32" y="{y}" class="{kind}" textLength="{len(part) * 10.2:.1f}" '
                       f'lengthAdjust="spacingAndGlyphs">{escape(part)}</text>')
            y += 28
        y += 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 {y}" role="img" aria-labelledby="t d">
<title id="t">Output of make demo in production-rag-example</title>
<desc id="d">{escape(" ".join(x.lstrip("!") for x in DATA["terminal"]))}</desc>
<style>text{{{MONO};font-size:17px;fill:#d5dbe3}} .g{{fill:#97a3b2}} .k{{fill:#fff;font-weight:700}} .h{{fill:#14181f}}</style>
<rect width="840" height="{y}" rx="10" fill="#161b22"/>
<text x="32" y="38" class="g">production-rag-example</text>
{chr(10).join(out)}
</svg>
'''


def picture(name, alt):
    return f'''<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/{name}-dark.svg">
  <img src="./assets/{name}-light.svg" alt="{escape(alt)}" width="100%">
</picture>'''


def readme():
    order = []  # citation numbers follow first use on the page

    def cite(i):
        if i not in order:
            order.append(i)
        return f'<sup><a href="{OWNER}{SOURCES[i]["repo"]}">[{order.index(i) + 1}]</a></sup>'

    def answer(question):
        _, kept = retrieve(question)
        return "\n\n".join(f'{SOURCES[i]["text"]} {cite(i)}' for _, i in kept) or f"*{REFUSAL}*"

    answer(DATA["hero"])  # the picture's [1], [2], [3] match the list below
    blocks = [f"### {q}\n\n{answer(q)}" for q in DATA["questions"]]
    blocks[1] += '\n\n<img src="./assets/terminal.svg" alt="Demo output: an injected line is stripped from a document, and a direct injection is blocked" width="100%">'
    year = ACTIVITY["years"][-1]
    latest = sorted(((v[-1], k) for k, v in ACTIVITY["commits"].items() if v[-1]), reverse=True)
    counts = ", ".join(f"{k} {n}" for n, k in latest)
    audience = "\n".join(f"- **{who}** {what}" for who, what in DATA["audience"])
    recent = "\n".join(f"- **{when}:** {what}" for when, what in DATA["recent"])
    order += [i for i in range(len(SOURCES)) if i not in order]
    listing = "\n".join(f'{n}. [{SOURCES[i]["repo"]}]({OWNER}{SOURCES[i]["repo"]})' for n, i in enumerate(order, 1))
    top = picture("answer", DATA["hero"] + " Answered with highlighted passages from my repositories.")
    return f'''<!-- Generated by ask.py from sources.json and activity.json. Edit those, then run: python3 ask.py --build -->
{top}

I'm AJackTi. I build backend services in Go and Rust, and RAG systems that show their sources. This profile works the same way: every answer cites a repository you can open, and a question without evidence gets no answer.

{(chr(10) * 2).join(blocks)}

### Who are these repositories for?

{audience}

### Which languages do you write?

Commits in {year}: {counts}.

{picture("languages", "Commits by language and year, 2017 to 2026")}

<sub>{ACTIVITY["method"]} Counted on {ACTIVITY["as_of"]}.</sub>

### What have you been doing lately?

{recent}

### Ask your own

```bash
git clone https://github.com/AJackTi/ajackti && cd ajackti
python3 ask.py "Can I run RAG on private documents?"
```

It needs Python 3 and nothing else. There is no model behind it, only [a short script](./ask.py) that ranks passages and refuses when the match is weak.

### Sources

{listing}
'''


def outputs():
    return {"README.md": readme(), "assets/answer-light.svg": hero("light"), "assets/answer-dark.svg": hero("dark"),
            "assets/languages-light.svg": languages("light"), "assets/languages-dark.svg": languages("dark"),
            "assets/terminal.svg": terminal()}


def main(argv):
    if argv == ["--build"]:
        for name, text in outputs().items():
            (ROOT / name).write_text(text, encoding="utf-8")
        return 0
    if argv == ["--check"]:
        stale = [n for n, t in outputs().items()
                 if not (ROOT / n).exists() or (ROOT / n).read_text(encoding="utf-8") != t]
        if stale:
            print("Out of date, run python3 ask.py --build:", ", ".join(stale))
        return bool(stale)
    if not argv or argv[0].startswith("-"):
        print(__doc__)
        return 2
    _, kept = retrieve(" ".join(argv))
    if not kept:
        print(REFUSAL)
    for n, (value, i) in enumerate(kept, 1):
        print(f'[{n}] {SOURCES[i]["text"]}\n    {OWNER}{SOURCES[i]["repo"]}  (score {value:.2f})\n')
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
