import re

def lookup_article(query, metadata):

    query = query.lower()

    article_match = re.search(
        r"điều\s+(\d+)",
        query
    )

    clause_match = re.search(
        r"khoản\s+(\d+)",
        query
    )

    if not article_match:
        return []

    article_number = article_match.group(1)

    clause_number = None

    if clause_match:
        clause_number = clause_match.group(1)

    results = []

    for item in metadata:

        if str(item["article_number"]) != article_number:
            continue

        if clause_number:

            if str(item.get("clause_number")) == clause_number:

                formatted_text = f"""
                    Điều {item['article_number']} - Khoản {item['clause_number']}

                    {item['article_title']}
                    

                    {item['content']}
                    """

                results.append(formatted_text)

        else:

            formatted_text = f"""
                    Điều {item['article_number']} - {item['article_title']}

                    {item['content']}
                    """

            results.append(formatted_text)

    return results

def is_article_lookup(query):

    query = query.lower()

    return bool(
        re.search(
            r"điều\s+\d+",
            query
        )
    )