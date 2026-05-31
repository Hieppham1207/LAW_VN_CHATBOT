def recall_at_k(
    retrieved_docs,
    gold_article
):

    for doc in retrieved_docs:

        if f"Điều {gold_article}" in doc:
            return 1

    return 0


def reciprocal_rank(
    retrieved_docs,
    gold_article
):

    for rank, doc in enumerate(
        retrieved_docs,
        start=1
    ):

        if f"Điều {gold_article}" in doc:

            return 1 / rank

    return 0