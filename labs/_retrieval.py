"""Retrieval: what your product knows. Load, chunk, rank. Standard library only.

    index = build_index()                 # reads product/corpus/
    hits = index.search("a question", k=3)
    hits[0] -> {"doc": "wins/riverside-school-retrofit", "title": ..., "part": 1,
                "score": 4.21, "text": "..."}

The ranking is BM25, the keyword ranking you met at Level 2. It is here because
it needs no model, no download and no index on disk, so the spine works the
minute you clone. It is not the last word. When your documents use different
words from your user's questions, swap `Index.search` for the embedding search
you built at Level 2 (`simple_rag/rag.py` in the practitioner kit). Nothing
else in the kit needs to change: keep the shape of a hit.

What goes in product/corpus/: .md and .txt files, in folders if you like.
PDFs are read too if you `pip install pypdf`. Check what a PDF really
extracts to before you trust it (`python labs/lab_1_spine.py --search "..."`).
"""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CORPUS = ROOT / "product" / "corpus"

CHUNK_CHARS = 900        # about a long paragraph. Small enough to rank, big enough to answer from.
K1, B = 1.5, 0.75        # the usual BM25 constants


# ── load ─────────────────────────────────────────────────────────────────────

def _read_pdf(path: Path) -> str:
    try:
        from pypdf import PdfReader   # optional, and slow to import, so lazy
    except ImportError:
        return ""
    return "\n\n".join((p.extract_text() or "") for p in PdfReader(str(path)).pages)


def load_docs(folder: Path = CORPUS) -> list[dict]:
    """Every .md, .txt and .pdf under the folder. The id is the path without its ending."""
    docs = []
    for path in sorted(folder.rglob("*")):
        if not path.is_file() or path.suffix.lower() not in (".md", ".txt", ".pdf"):
            continue
        text = _read_pdf(path) if path.suffix.lower() == ".pdf" else path.read_text(encoding="utf-8", errors="replace")
        if not text.strip():
            continue                      # an empty or scanned file adds nothing to rank
        doc_id = path.relative_to(folder).with_suffix("").as_posix()
        first = next((ln.strip() for ln in text.splitlines() if ln.strip()), doc_id)
        docs.append({"id": doc_id, "title": first.lstrip("# ").strip()[:120], "text": text})
    return docs


# ── chunk ────────────────────────────────────────────────────────────────────

def chunk(doc: dict, size: int = CHUNK_CHARS) -> list[dict]:
    """Split on blank lines, then pack paragraphs up to `size` characters.

    A paragraph longer than `size` is cut at `size`. That is the simplest rule
    that works, and it is also where retrieval quietly loses facts: a clause at
    the end of a long document lands in a late chunk that may never rank.
    When Lab 2 shows you that failure, this function is the place to look."""
    paras = [p.strip() for p in re.split(r"\n\s*\n", doc["text"]) if p.strip()]
    pieces: list[str] = []
    for p in paras:
        while len(p) > size:
            pieces.append(p[:size])
            p = p[size:]
        pieces.append(p)
    chunks, cur = [], ""
    for p in pieces:
        if cur and len(cur) + len(p) + 2 > size:
            chunks.append(cur)
            cur = p
        else:
            cur = f"{cur}\n\n{p}" if cur else p
    if cur:
        chunks.append(cur)
    return [{"doc": doc["id"], "title": doc["title"], "part": i + 1, "text": c}
            for i, c in enumerate(chunks)]


# ── rank ─────────────────────────────────────────────────────────────────────

def words(text: str) -> list[str]:
    """Lower-case word tokens. Structural parsing only: this splits text, it judges nothing."""
    return re.findall(r"[a-z0-9]+", text.lower())


class Index:
    def __init__(self, docs: list[dict]):
        self.docs = {d["id"]: d for d in docs}
        self.chunks = [c for d in docs for c in chunk(d)]
        self._tf = [Counter(words(c["title"] + " " + c["text"])) for c in self.chunks]
        self._len = [sum(tf.values()) for tf in self._tf]
        self._avg = (sum(self._len) / len(self._len)) if self._len else 0.0
        df: Counter = Counter()
        for tf in self._tf:
            df.update(tf.keys())
        n = len(self.chunks)
        self._idf = {w: math.log(1 + (n - f + 0.5) / (f + 0.5)) for w, f in df.items()}

    def search(self, query: str, k: int = 3) -> list[dict]:
        """Top-k chunks for the query. A chunk that shares no word with it is not returned."""
        q = words(query)
        scored = []
        for i, tf in enumerate(self._tf):
            s = 0.0
            for w in q:
                f = tf.get(w, 0)
                if f:
                    s += self._idf[w] * f * (K1 + 1) / (f + K1 * (1 - B + B * self._len[i] / self._avg))
            if s > 0:
                scored.append((s, i))
        scored.sort(key=lambda x: (-x[0], x[1]))
        return [dict(self.chunks[i], score=round(s, 3)) for s, i in scored[:max(0, int(k))]]

    def read(self, doc_id: str) -> dict | None:
        return self.docs.get(doc_id)


def build_index(folder: Path = CORPUS) -> Index:
    return Index(load_docs(folder))
