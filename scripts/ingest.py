import json
import pickle
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

KB_DIR = Path("data/kb")
STORE_DIR = Path("app/rag/store")

STORE_DIR.mkdir(parents=True, exist_ok=True)

model = SentenceTransformer("all-MiniLM-L6-v2")


def chunk_text(text, chunk_size=1000, overlap=200):
    chunks = []

    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


documents = []

for md_file in KB_DIR.glob("*.md"):

    text = md_file.read_text(encoding="utf-8")

    chunks = chunk_text(text)

    for chunk in chunks:
        documents.append(
            {
                "source": md_file.name,
                "text": chunk,
            }
        )

texts = [doc["text"] for doc in documents]

embeddings = model.encode(
    texts,
    convert_to_numpy=True,
)

dimension = embeddings.shape[1]

index = faiss.IndexFlatL2(dimension)

index.add(embeddings.astype("float32"))

faiss.write_index(
    index,
    str(STORE_DIR / "finance.index"),
)

with open(
    STORE_DIR / "documents.pkl",
    "wb",
) as f:
    pickle.dump(documents, f)

print("✅ FAISS index created")
print(f"Chunks indexed: {len(documents)}")