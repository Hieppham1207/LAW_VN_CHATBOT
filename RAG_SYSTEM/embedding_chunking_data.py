import json
import faiss
import numpy as np
import pickle
from sentence_transformers import SentenceTransformer

# =========================
# CONFIG
# =========================

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

INDEX_PATH = "../data/processed/social_insurance/faiss.index"

METADATA_PATH = "../data/processed/social_insurance/metadata.pkl"

# =========================
# lOAD CHUNKS + MODEL
# =========================
print("Loading embedding model...")

model = SentenceTransformer(MODEL_NAME)

chunks = []

with open("../data/processed/social_insurance/social_insurance_chunks.jsonl","r",encoding="utf-8") as f:

    for line in f:

        chunks.append(json.loads(line))

print("Loading file + model successfully!")

# =========================
# EMBEDDING  FULL_TEXT OF CHUNKS
# =========================
texts = [chunk["full_context"] for chunk in chunks]

print("Creating embeddings...")

embeddings = model.encode(
                        texts,
                        show_progress_bar=True,
                        normalize_embeddings=True
                        )

embeddings = np.array(
                        embeddings,
                        dtype="float32"
                        )

print("Embedding shape:", embeddings.shape)

# =========================
# CREATE AND SAVE FAISS INDEX
# =========================

dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)

index.add(embeddings)

print(f"Total vectors: {index.ntotal}")

faiss.write_index(index, INDEX_PATH)

print(f"Saved index to {INDEX_PATH}")

# =========================
# SAVE METADATA
# =========================
with open(METADATA_PATH, "wb") as f:

    pickle.dump(chunks, f)

print(f"Saved metadata to {METADATA_PATH}")
