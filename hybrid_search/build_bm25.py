import pickle

from rank_bm25 import BM25Okapi


with open(
    "data/processed/tax/metadata.pkl", # Thay đổi đường dẫn để chỉ đến file metadata.pkl
    "rb"
) as f:
    metadata = pickle.load(f)

documents = []

for item in metadata:

    documents.append(
        item["full_context"]
    )

tokenized_docs = [
    doc.lower().split()
    for doc in documents
]

bm25 = BM25Okapi(tokenized_docs)

with open(
    "data/processed/tax/bm25.pkl",
    "wb"
) as f:
    pickle.dump(
        bm25,
        f
    )

print("BM25 Saved")