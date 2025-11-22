# astro/rag/rag_indexer.py

"""
Build FAISS Vector DB for Daily Prediction RAG Engine.

This index will contain:
- Tithi rules
- Nakshatra rules
- Yoga rules
- Karana rules
- Moon transit rules
- Planet transit rules
- Classical Jyotish snippets from Vedic texts
- Remedies (daily only)

Run this file whenever you add new data.
"""

# astro/rag/rag_indexer.py
import os
import json
import pickle
from typing import List, Dict, Any, Tuple
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
from tqdm import tqdm

DATA_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../rag/data/v2"))
EMBED_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-mpnet-base-v2"  # good multilingual model
EMBED_DIM = 768  # model dependent; mpnet uses 768
VECTOR_STORE_PATH = os.path.join(os.path.dirname(__file__), "embed", "vector_store.pkl")
FAISS_INDEX_PATH = os.path.join(os.path.dirname(__file__), "embed", "faiss.index")

CHUNK_SIZE = 1800  # characters per chunk (tune)

def _read_file(path: str) -> Tuple[str, Dict[str, Any]]:
    """Read JSON or TXT file and return text and source metadata."""
    name = os.path.basename(path)
    if path.lower().endswith(".json"):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # If top-level is dict with many entries, flatten reasonably
        # We'll stringify but keep file and keys in metadata
        text = json.dumps(data, ensure_ascii=False)
        meta = {"source": name, "path": path}
        return text, meta
    else:
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        meta = {"source": name, "path": path}
        return text, meta

def _chunk_text(txt: str, size: int = CHUNK_SIZE) -> List[str]:
    chunks = []
    i = 0
    n = len(txt)
    while i < n:
        chunk = txt[i:i+size]
        chunks.append(chunk.strip())
        i += size
    return chunks

def walk_data_files(root: str) -> List[str]:
    paths = []
    for dirpath, _, filenames in os.walk(root):
        for fn in filenames:
            if fn.lower().endswith((".json", ".txt", ".md")):
                paths.append(os.path.join(dirpath, fn))
    return paths

def build_embeddings(model_name=EMBED_MODEL_NAME):
    print("Loading embedding model:", model_name)
    model = SentenceTransformer(model_name)
    files = walk_data_files(DATA_ROOT)
    docs = []  # (text, meta)
    for p in files:
        try:
            txt, meta = _read_file(p)
            chunks = _chunk_text(txt)
            for idx, c in enumerate(chunks):
                docs.append({"text": c, "meta": {**meta, "chunk_index": idx}})
        except Exception as e:
            print("ERR reading", p, e)
    print(f"Total chunks: {len(docs)}")

    # compute embeddings in batches
    batch_size = 64
    embeddings = []
    texts = [d["text"] for d in docs]
    for i in tqdm(range(0, len(texts), batch_size)):
        batch = texts[i:i+batch_size]
        emb = model.encode(batch, show_progress_bar=False, convert_to_numpy=True)
        embeddings.append(emb)
    if embeddings:
        embeddings = np.vstack(embeddings)
    else:
        embeddings = np.zeros((0, EMBED_DIM), dtype=np.float32)

    # build faiss index
    index = faiss.IndexFlatIP(EMBED_DIM)  # dot-product for cosine if normalized
    faiss.normalize_L2(embeddings)
    index.add(embeddings.astype(np.float32))

    # Persist
    os.makedirs(os.path.dirname(VECTOR_STORE_PATH), exist_ok=True)
    with open(VECTOR_STORE_PATH, "wb") as f:
        pickle.dump({"docs": docs}, f)
    faiss.write_index(index, FAISS_INDEX_PATH)
    print("Saved vector store and faiss index.")
    return True

if __name__ == "__main__":
    build_embeddings()
