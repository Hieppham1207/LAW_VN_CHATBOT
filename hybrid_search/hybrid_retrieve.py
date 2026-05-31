
from rank_bm25 import BM25Okapi
import numpy as np

def faiss_search(
    query_embedding,
    index,
    metadata,
    top_k=20
):

    scores, indices = index.search(
        query_embedding,
        top_k
    )

    candidates = []

    for idx in indices[0]:

        candidates.append(
            metadata[idx]
        )

    return candidates

def bm25_search(
    query,
    bm25,
    metadata,
    top_k=20
):

    tokenized_query = query.lower().split()

    scores = bm25.get_scores(
        tokenized_query
    )

    top_indices = np.argsort(
        scores
    )[::-1][:top_k]

    candidates = []

    for idx in top_indices:

        candidates.append(
            metadata[idx]
        )

    return candidates