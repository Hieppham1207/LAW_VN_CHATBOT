def rrf_fusion(bm25_results, faiss_results, k=60):
    score_map = {}

    # BM25
    for rank, doc in enumerate(bm25_results):
        doc_id = doc["chunk_id"]
        score_map[doc_id] = score_map.get(doc_id, 0) + 1 / (k + rank + 1)

    # FAISS
    for rank, doc in enumerate(faiss_results):
        doc_id = doc["chunk_id"]
        score_map[doc_id] = score_map.get(doc_id, 0) + 1 / (k + rank + 1)

    return score_map