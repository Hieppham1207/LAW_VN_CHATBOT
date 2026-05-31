from fastapi import FastAPI
from pydantic import BaseModel
from RAG_SYSTEM.function_calling import chatbot


app = FastAPI()

# ====== request schema ======
class Query(BaseModel):
    question: str
@app.get("/")
def home():
    return {"message": "API is running"}
# ====== API endpoint ======
@app.post("/chat")
def chat(query: Query):
    answer = chatbot(query.question)
    return  answer
