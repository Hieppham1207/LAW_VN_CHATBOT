import json
import pickle
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

model = SentenceTransformer(MODEL_NAME)

with open("data/faq/faq.json","r",encoding="utf-8") as f:

    faq_data = json.load(f)

questions = [
    item["question"]
    for item in faq_data
]

embeddings = model.encode(
    questions,
    convert_to_numpy=True,
    normalize_embeddings=True
)

dimension = embeddings.shape[1]

index = faiss.IndexFlatIP(dimension)

index.add(
    embeddings.astype("float32")
)

faiss.write_index(
    index,
    "faq.index"
)

with open(
    "faq_metadata.pkl",
    "wb"
) as f:

    pickle.dump(
        faq_data,
        f
    )