import re
import json
def chunk_legal_articles(articles, law_name):

    chunks = []

    for article in articles:

        chapter = article.get("chapter")
        article_number = article.get("article_number")
        article_title = article.get("title")
        source_url = article.get("source_url")

        content_list = article.get("content", [])

        current_clause = None

        clause_pattern = re.compile(r"^(\d+)\.\s*(.*)")

        for paragraph in content_list:

            paragraph = paragraph.strip()

            if not paragraph:
                continue

            match = clause_pattern.match(paragraph)

            # =========================
            # NEW CLAUSE
            # =========================

            if match:

                # save previous clause
                if current_clause:
                    chunks.append(current_clause)

                clause_number = match.group(1)

                clause_content = match.group(2).strip()

                chunk_id = (
                    f"{law_name}_"
                    f"{article_number}_"
                    f"{clause_number}"
                )

                full_context = (
                    f"{chapter} | "
                    f"Điều {article_number}. {article_title} | "
                    f"Khoản {clause_number} | "
                    f"{clause_content}"
                )

                current_clause = {

                    "chunk_id": chunk_id,

                    "law_name": law_name,

                    "chapter": chapter,

                    "article_number": article_number,

                    "article_title": article_title,

                    "clause_number": clause_number,

                    "content": clause_content,

                    "full_context": full_context,

                    "source_url": source_url
                }

            else:

                # append to previous clause
                if current_clause:

                    current_clause["content"] += " " + paragraph

                    current_clause["full_context"] += " " + paragraph

                # article without clauses
                else:

                    chunk_id = (
                        f"{law_name}_"
                        f"{article_number}"
                    )

                    full_context = (
                        f"{chapter} | "
                        f"Điều {article_number}. {article_title} | "
                        f"{paragraph}"
                    )

                    chunks.append({

                        "chunk_id": chunk_id,

                        "law_name": law_name,

                        "chapter": chapter,

                        "article_number": article_number,

                        "article_title": article_title,

                        "clause_number": None,

                        "content": paragraph,

                        "full_context": full_context,

                        "source_url": source_url
                    })

        if current_clause:
            chunks.append(current_clause)

    return chunks

# Load articles from JSONL file
articles = []

with open("../data/raw/tax/personal_income.jsonl","r",encoding="utf-8") as f:
    for line in f:
        articles.append(json.loads(line))

# =========================
# CHUNKING
# =========================

chunks = chunk_legal_articles(articles,law_name="personal_income_2025")

print(f"Total chunks: {len(chunks)}")

# =========================
# PREVIEW
# =========================

# for chunk in chunks[:5]:
#     print("=" * 80)
#     print(json.dumps(chunk,ensure_ascii=False,indent=2))

# =========================
# SAVE CHUNKS
# =========================

with open("../data/processed/tax/personal_income_chunks.jsonl","w",encoding="utf-8") as f:
    for chunk in chunks:
        f.write(json.dumps(chunk,ensure_ascii=False) + "\n")

print("Saved to legal_chunks.jsonl")
