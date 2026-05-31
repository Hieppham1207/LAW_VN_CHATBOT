import numpy as np
from RAG_SYSTEM.retrieve_rerank import find_relevant
from sentence_transformers import SentenceTransformer
from Agents.conversation_rewrite_agent import ConversationRewriteAgent
from Agents.routing_agent import RoutingAgent
from Agents.query_decompostion_agent import QueryDecompositionAgent
from Agents.match_regex import is_article_lookup, lookup_article
from RAG_SYSTEM.load_resource import load_domain_resources

from FAQ.faq_search import FAQSearcher



# Load embedding model
model = SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")

# Function to embed query
def embed_query(query, model):
    query_embedding = model.encode([query],normalize_embeddings=True)
    query_embedding = np.array(query_embedding,dtype="float32")
    return query_embedding

# =========================
# Function to call LLM
# =========================

# Import Google Gemini API
import google.generativeai as genai
import os

gemini_api_key = os.getenv("GEMINI_API_KEY", "Your_API_Key")
genai.configure(api_key=gemini_api_key)

# Function
def call_gemini(question, context):
    prompt = f""" You are a Vietnamese legal assistant.

            Answer ONLY using the provided legal context.

            If the context contains partially relevant information,
            try your best to answer.

            Do NOT say "Không tìm thấy trong luật"
            unless the information is truly missing.
            Documents : {context}
            Question: {question}

            Always cite:

            * article number
            * clause number if available
        """
    
    model  = genai.GenerativeModel("gemini-2.5-flash")
    response = model.generate_content(prompt)
    return response.text

conversation_agent = ConversationRewriteAgent() # Query rewriting agent
routing_agent = RoutingAgent()  # Domain routing agent
faq_searcher = FAQSearcher()
decomposition_agent = QueryDecompositionAgent()

# Function to find relevant chunks and rerank
def chatbot(query):

    # FAQ
    faq_result = faq_searcher.search(query)

    if faq_result["found"]:
        return {
            "answer": faq_result["answer"],
            "source": "FAQ"
        }

    # Conversation Rewrite
    query = conversation_agent.rewrite(query)

    # Domain Routing
    domain = routing_agent.route(query)

    index, metadata, bm25 = load_domain_resources(domain)

    # Article Lookup
    if is_article_lookup(query):

        docs = lookup_article(query, metadata)

        if docs:
            return {
                "answer": "\n\n".join(docs),
                "source": "ARTICLE_LOOKUP"
            }

    # Query Decomposition
    if len(query.split()) < 15:
        sub_queries = [query]
    else:
        sub_queries = decomposition_agent.decompose(query)

    # Retrieval
    all_docs = []

    for sub_query in sub_queries:

        query_embedding = embed_query(
            sub_query,
            model
        )

        docs = find_relevant(
            query=sub_query,
            query_embedding=query_embedding,
            index=index,
            bm25=bm25,
            metadata=metadata,
            top_k=30
        )

        all_docs.extend(docs)

    # Remove duplicate
    all_docs = list(
        dict.fromkeys(all_docs)
    )[:15]

    context = "\n".join(all_docs[:5])

    answer = call_gemini(
        query,
        context
    )

    return {
        "answer": answer,
        "source": "RAG"
    }