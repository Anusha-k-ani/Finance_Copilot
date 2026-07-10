import pickle
from functools import lru_cache
from pathlib import Path

import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

STORE_DIR = Path(__file__).resolve().parent / "store"


@lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    return SentenceTransformer("all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def _get_index_and_documents():
    index = faiss.read_index(str(STORE_DIR / "finance.index"))

    with open(STORE_DIR / "documents.pkl", "rb") as file:
        documents = pickle.load(file)

    corpus = [doc["text"] for doc in documents]
    tokenized_corpus = [doc.lower().split() for doc in corpus]
    bm25 = BM25Okapi(tokenized_corpus)

    return index, documents, bm25


def hybrid_search(query: str, top_k: int = 5):
    index, documents, bm25 = _get_index_and_documents()
    model = _get_model()

    query_embedding = model.encode([query], convert_to_numpy=True).astype("float32")
    distances, indices = index.search(query_embedding, top_k)

    semantic_results = {}
    for score, idx in zip(distances[0], indices[0]):
        semantic_results[idx] = float(score)

    tokenized_query = query.lower().split()
    bm25_scores = bm25.get_scores(tokenized_query)

    keyword_results = {
        idx: float(score)
        for idx, score in enumerate(bm25_scores)
        if score > 0
    }

    combined = {}

    for idx in set(semantic_results.keys()).union(keyword_results.keys()):
        semantic_score = semantic_results.get(idx, 1000.0)
        keyword_score = keyword_results.get(idx, 0.0)

        combined[idx] = keyword_score - (semantic_score / 100)

    ranked = sorted(combined.items(), key=lambda x: x[1], reverse=True)

    results = []

    for idx, score in ranked[:top_k]:
        results.append(
            {
                "source": documents[idx]["source"],
                "text": documents[idx]["text"],
                "score": round(score, 4),
            }
        )

    return results


if __name__ == "__main__":
    query = input("Enter your query: ")

    results = hybrid_search(query)

    print("\nTop Results\n")

    for i, result in enumerate(results, 1):
        print(f"{i}. {result['source']} ({result['score']})")
        print(result["text"][:250])
        print("-" * 60)
