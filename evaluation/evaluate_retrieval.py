import json
import numpy as np
import os
import sys
import json
import numpy as np

ROOT_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

sys.path.append(ROOT_DIR)
from sentence_transformers import SentenceTransformer

from metrics import (
    recall_at_k,
    reciprocal_rank
)

from RAG_SYSTEM.retrieve_rerank import find_relevant
from RAG_SYSTEM.load_resource import load_domain_resources

model = SentenceTransformer(
    "paraphrase-multilingual-MiniLM-L12-v2"
)

def embed_query(query):

    embedding = model.encode(
        [query],
        normalize_embeddings=True
    )

    return np.array(
        embedding,
        dtype="float32"
    )

index, metadata, bm25 = load_domain_resources(
    "labor_law"
)
DATASET_PATH = os.path.join(
    os.path.dirname(__file__),
    "dataset.json"
)

with open(
    DATASET_PATH,
    "r",
    encoding="utf-8"
) as f:

    dataset = json.load(f)


recall_scores = []
mrr_scores = []

for sample in dataset:

    question = sample["question"]

    gold_article = sample[
        "gold_article"
    ]

    query_embedding = embed_query(
        question
    )

    docs = find_relevant(
        query=question,
        query_embedding=query_embedding,
        index=index,
        bm25=bm25,
        metadata=metadata,
        top_k=10
    )

    recall_scores.append(
        recall_at_k(
            docs,
            gold_article
        )
    )

    mrr_scores.append(
        reciprocal_rank(
            docs,
            gold_article
        )
    )

    print(
        question,
        "=>",
        recall_scores[-1]
    )

print()

print(
    "Recall@10:",
    sum(recall_scores)
    /
    len(recall_scores)
)

print(
    "MRR:",
    sum(mrr_scores)
    /
    len(mrr_scores)
)