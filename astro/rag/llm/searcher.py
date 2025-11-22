# astro/rag/llm/searcher.py
import os
import glob
import json
from typing import List, Dict, Optional, Tuple

try:
    import pdfplumber
except Exception:
    pdfplumber = None

SOURCE_DIR = os.environ.get("RAG_SOURCE_DIR", "astro/rag/source_texts")

def _read_txt(path: str) -> str:
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def _read_pdf(path: str) -> str:
    if not pdfplumber:
        raise RuntimeError("pdfplumber not installed; install it or provide text files.")
    text_parts = []
    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            text_parts.append(f"\n\n---PAGE_{i}---\n")
            text_parts.append(page.extract_text() or "")
    return "".join(text_parts)

def index_corpus():
    """
    Build a light-weight index: map filename -> text. Not persisted.
    Use for immediate ad-hoc search.
    """
    files = glob.glob(os.path.join(SOURCE_DIR, "**/*"), recursive=True)
    index = {}
    for p in files:
        if os.path.isdir(p):
            continue
        ext = os.path.splitext(p)[1].lower()
        try:
            if ext in [".txt", ".md", ".utf8"]:
                text = _read_txt(p)
            elif ext in [".pdf"]:
                text = _read_pdf(p)
            else:
                # skip other binary types for now
                continue
        except Exception as e:
            print(f"[searcher] skipping {p}: {e}")
            continue
        index[p] = text
    return index

def find_exact_snippets(query_terms: List[str], context_chars: int = 200, max_hits: int = 5) -> List[Dict]:
    """
    Simple search: find occurrences of any query term string in corpus text.
    Returns list of dicts: {filename, snippet, snippet_before, snippet_after, location_hint}
    """
    index = index_corpus()
    hits = []
    qlower = [q.lower() for q in query_terms]
    for path, text in index.items():
        text_lower = text.lower()
        for q in qlower:
            start = 0
            while True:
                idx = text_lower.find(q, start)
                if idx == -1:
                    break
                s = max(0, idx - context_chars)
                e = min(len(text), idx + len(q) + context_chars)
                snippet = text[s:e]
                # try to infer page marker in PDFs if present
                page_hint = None
                if "---PAGE_" in snippet:
                    # give a rough page hint by finding nearest PAGE_x marker
                    pi = snippet.rfind("---PAGE_")
                    try:
                        page_hint = snippet[pi:pi+30].split("---")[1]
                    except Exception:
                        page_hint = None
                hits.append({
                    "filename": path,
                    "query": q,
                    "snippet": snippet.strip(),
                    "context_start": s,
                    "context_end": e,
                    "location_hint": page_hint
                })
                if len(hits) >= max_hits:
                    return hits
                start = idx + len(q)
    return hits

def search_for_verse_candidates(shastra: str, hint: Optional[str]=None, max_hits:int=5) -> List[Dict]:
    """
    Top-level helper used by generator.
    `shastra` and `hint` are used only for query construction.
    """
    # simple heuristic: search for shastra name and hint words
    terms = [shastra]
    if hint:
        terms += [x.strip() for x in hint.split() if len(x) > 3][:3]
    # also search for Devanagari common characters like 'श्री' or '॥' if the file is Sanskrit
    terms += ["श्री", "॥"]
    hits = find_exact_snippets(terms, max_hits=max_hits)
    return hits
