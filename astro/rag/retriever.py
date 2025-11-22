# astro/rag/rag_retriever.py

"""
RAG Retriever for Daily Prediction Engine.

Takes structured search queries like:
- moon_transit = "Moon in 10th house"
- tithi = "Tritiya"
- nakshatra = "Rohini"

Returns top-k relevant classical snippets from vector DB.
"""

# astro/rag/rag_retriever.py
import os
import pickle
from typing import List, Dict, Any
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
from pathlib import Path

BASE_DIR = Path(__file__).parent
VECTOR_STORE_PATH = BASE_DIR / "embed" / "vector_store.pkl"
FAISS_INDEX_PATH = BASE_DIR / "embed" / "faiss.index"
EMBED_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
EMBED_DIM = 768

# load once
_model = SentenceTransformer(EMBED_MODEL_NAME)
_index = None
_docs = None

def _load_index():
    global _index, _docs
    if _index is not None:
        return
    if not FAISS_INDEX_PATH.exists() or not VECTOR_STORE_PATH.exists():
        raise RuntimeError("Vector store not found. Run rag_indexer.py first.")
    _index = faiss.read_index(str(FAISS_INDEX_PATH))
    with open(VECTOR_STORE_PATH, "rb") as f:
        payload = pickle.load(f)
    _docs = payload["docs"]

def query(query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
    _load_index()
    q_emb = _model.encode([query_text], convert_to_numpy=True)
    faiss.normalize_L2(q_emb)
    D, I = _index.search(q_emb.astype("float32"), top_k)
    res = []
    for score, idx in zip(D[0], I[0]):
        if idx < 0: 
            continue
        doc = _docs[idx]
        res.append({
            "score": float(score),
            "text": doc["text"],
            "meta": doc["meta"]
        })
    return res

def query_toon(query_text: str, top_k: int = 5) -> Dict[str, Any]:
    """
    Returns a compact 'TOON' dictionary summarizing the retrieved documents.
    TOON structure:
      {
        "query": "...",
        "hits": [
           {"src": "phaldeepika_moon_transit.json", "snippet": "...", "score": 0.98}
        ]
      }
    """
    hits = query(query_text, top_k=top_k)
    toon_hits = []
    for h in hits:
        m = h["meta"]
        src = m.get("source") or m.get("path")
        snippet = h["text"][:800]  # short snippet; LLM can expand if needed
        toon_hits.append({"src": src, "snippet": snippet, "score": h["score"]})
    return {"query": query_text, "hits": toon_hits}

if __name__ == "__main__":
    q = "Moon in Cancer today emotional effects"
    print(query_toon(q, top_k=5))
