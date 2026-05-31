import faiss
import pickle

# def load_domain_resources(domain):

#     base_path = f"data/processed/{domain}"

#     # =========================
#     # LOAD FAISS
#     # =========================

#     index = faiss.read_index(
#         f"{base_path}/faiss.index"
#     )

#     # =========================
#     # LOAD METADATA
#     # =========================

#     with open(
#         f"{base_path}/metadata.pkl",
#         "rb"
#     ) as f:

#         metadata = pickle.load(f)

#     return index, metadata

def load_domain_resources(domain):

    index = faiss.read_index(
        f"data/processed/{domain}/faiss.index"
    )

    with open(
        f"data/processed/{domain}/metadata.pkl",
        "rb"
    ) as f:
        metadata = pickle.load(f)

    with open(
        f"data/processed/{domain}/bm25.pkl",
        "rb"
    ) as f:
        bm25 = pickle.load(f)

    return index, metadata, bm25