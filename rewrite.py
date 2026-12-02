"""Rule-based query rewriting for retrieval: stopword drop, synonym expansion, multi-query split."""
from __future__ import annotations
import re

STOP = set("a an the is are was were be been do does did have has had i me my we our you your he she it its they them his her their what which who how when where why can could should would will or and but not no to of for in on at with as by from about please tell show give".split())
SYNONYMS = {
    "cheap": ["inexpensive", "affordable", "low cost"],
    "fast": ["quick", "rapid", "speedy"],
    "fix": ["repair", "resolve", "solve"],
    "error": ["bug", "issue", "problem"],
    "buy": ["purchase", "order"],
    "big": ["large", "huge"],
    "movie": ["film"],
    "job": ["position", "role", "vacancy"],
    "cheapest": ["cheap", "inexpensive", "affordable"],
    "money": ["refund"],
}


def tokenize(q: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", q.lower())


def base_rewrite(q: str) -> str:
    """Drop question scaffolding and stopwords; keep content words in order."""
    return " ".join(t for t in tokenize(q) if t not in STOP)


def expand(q: str, max_extra: int = 2) -> str:
    """base rewrite plus synonym expansions of content words."""
    out = tokenize(base_rewrite(q))
    for t in list(out):
        out += SYNONYMS.get(t, [])[:max_extra]
    return " ".join(out)


def multi_query(q: str) -> list[str]:
    """One focused rewrite plus one expanded variant; split 'A and B' questions into two."""
    qs = []
    for part in re.split(r"\band\b|&", q.lower()):
        b = base_rewrite(part)
        if b and b not in qs:
            qs.append(b)
    if not qs:
        b = base_rewrite(q) or " ".join(tokenize(q))
        qs = [b]
    e = expand(q)
    if e and e not in qs:
        qs.append(e)
    return qs


def bm25_score(query: str, doc: str, k1: float = 1.2, b: float = 0.75, avgdl: float = 10.0) -> float:
    q, d = tokenize(query), tokenize(doc)
    tf = {t: d.count(t) for t in set(q)}
    dl = len(d) or 1
    return sum((f * (k1 + 1)) / (f + k1 * (1 - b + b * dl / avgdl)) for f in tf.values())


def retrieve(rewrites: list[str], docs: list[str], top: int = 3, k1: float = 1.2, b: float = 0.75):
    """Corpus-aware BM25 over the union of rewrites, with real IDF from the docs."""
    import math
    toks = [tokenize(d) for d in docs]
    n = len(docs)
    df = {}
    for ts in toks:
        for t in set(ts):
            df[t] = df.get(t, 0) + 1
    avgdl = sum(len(ts) for ts in toks) / max(n, 1)
    def idf(t):
        return math.log(1 + (n - df.get(t, 0) + 0.5) / (df.get(t, 0) + 0.5))
    scores = {}
    for r in rewrites:
        rts = set(tokenize(r))
        for i, ts in enumerate(toks):
            dl = len(ts) or 1
            s = sum(idf(t) * (ts.count(t) * (k1 + 1)) / (ts.count(t) + k1 * (1 - b + b * dl / avgdl)) for t in rts)
            scores[i] = scores.get(i, 0) + s
    return sorted(scores.items(), key=lambda x: -x[1])[:top]
