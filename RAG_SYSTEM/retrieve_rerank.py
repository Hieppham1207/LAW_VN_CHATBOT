# from sentence_transformers import CrossEncoder

# def find_relevant(query, index,query_embedding, metadata, top_k = 20):
#     # EMBEDDING SEARCH
#     reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
#     scores, indices = index.search(query_embedding,top_k)
#     candidates = []
#     for idx in indices[0]:
#         item = metadata[idx]
#         candidates.append(item)
#     # ========================
#     # RERANK
#     # =========================
#     pairs = []
#     for item in candidates:
#         pairs.append((query,item["full_context"]))

#     rerank_scores = reranker.predict(pairs)

#     # =========================
#     # SORT
#     # =========================

#     reranked = list(zip(candidates, rerank_scores))
#     reranked.sort(key=lambda x: x[1],reverse=True)

#     # =========================
#     # FINAL RESULTS
#     # =========================
#     final_docs = []
#     for item, score in reranked[:5]:
#         final_docs.append(item["full_context"])
#     return final_docs


from sentence_transformers import CrossEncoder
from hybrid_search.hybrid_rrf import rrf_fusion
from hybrid_search.hybrid_retrieve import (
    bm25_search,
    faiss_search
)

reranker = CrossEncoder(
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


def find_relevant(query, index, bm25, query_embedding, metadata, top_k=30):

    # =========================
    # RETRIEVE
    # =========================

    bm25_results = bm25_search(query, bm25, metadata, top_k)
    faiss_results = faiss_search(query_embedding, index, metadata, top_k)

    # =========================
    # RRF FUSION (IMPORTANT CHANGE)
    # =========================

    fused_scores = rrf_fusion(
        bm25_results,
        faiss_results,
        k=60
    )

    # sort by score
    sorted_docs = sorted(
        fused_scores.items(),
        key=lambda x: x[1],
        reverse=True
    )

    # =========================
    # BUILD CANDIDATES
    # =========================
    metadata_map = {
    item["chunk_id"]: item
    for item in metadata
}
    candidates = []
    for doc_id, score in sorted_docs[:top_k]:

        doc = metadata_map[doc_id]
        doc["rrf_score"] = score
        candidates.append(doc)

    # =========================
    # RERANK
    # =========================

    pairs = [
        (query, item["full_context"])
        for item in candidates
    ]

    rerank_scores = reranker.predict(pairs)

    reranked = list(zip(candidates, rerank_scores))

    reranked.sort(key=lambda x: x[1], reverse=True)

    # =========================
    # FINAL OUTPUT
    # =========================

    final_docs = [
        item["full_context"]
        for item, _ in reranked[:10]
    ]

    return final_docs