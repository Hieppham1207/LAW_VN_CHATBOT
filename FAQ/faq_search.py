import pickle
import faiss
import numpy as np

from sentence_transformers import SentenceTransformer


class FAQSearcher:

    def __init__(self):

        self.model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

        self.index = faiss.read_index("FAQ/faq.index")

        with open(
            "FAQ/faq_metadata.pkl",
            "rb"
        ) as f:

            self.metadata = pickle.load(f)

    def search(
        self,
        query,
        threshold=0.85
    ):

        query_embedding = self.model.encode(
            [query],
            normalize_embeddings=True
        )

        scores, indices = self.index.search(
            np.array(
                query_embedding,
                dtype=np.float32
            ),
            1
        )

        score = float(scores[0][0])

        idx = int(indices[0][0])

        if score >= threshold:

            return {
                "found": True,
                "answer": self.metadata[idx]["answer"],
                "score": score
            }

        return {
            "found": False,
            "score": score
        }