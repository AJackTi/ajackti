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
    order += [i for i in range(len(SOURCES)) if i not in order]
    listing = "\n".join(f'{n}. [{SOURCES[i]["repo"]}]({OWNER}{SOURCES[i]["repo"]})' for n, i in enumerate(order, 1))
    alt = escape(DATA["hero"] + " Answered with highlighted passages from my repositories.")
    return f'''<!-- Generated by ask.py from sources.json. Edit those, then run: python3 ask.py --build -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/answer-dark.svg">
  <img src="./assets/answer-light.svg" alt="{alt}" width="100%">
</picture>

I'm AJackTi. I build backend services in Go and Rust, and RAG systems that show their sources. This profile works the same way: every answer cites a repository you can open, and a question without evidence gets no answer.

{(chr(10) * 2).join(blocks)}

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
    return {"README.md": readme(), "assets/answer-light.svg": hero("light"), "assets/answer-dark.svg": hero("dark")}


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
