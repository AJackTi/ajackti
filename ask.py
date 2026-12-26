#!/usr/bin/env python3
"""Ask this profile a question. Standard library only, no model, no network.

    python3 ask.py "Can I run RAG on private documents?"

Retrieval is BM25 over sources.json. Answers are the retrieved passages,
word for word; each one is a short summary of the repository it cites. If the
best passage covers too little of the question, there is no answer.
"""
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = json.loads((ROOT / "sources.json").read_text(encoding="utf-8"))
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


def main(argv):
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
