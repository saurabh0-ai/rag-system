from fastapi import FastAPI, Depends
from app.rag_pipeline import load_qa_chain
from app.security import create_token, verify_token

app = FastAPI(title="Finance RAG Chatbot")

qa_chain = load_qa_chain()


@app.get("/")
def home():
    return {"message": "Finance RAG Chatbot running 🚀"}


@app.post("/login")
def login():
    return {"token": create_token({"user": "admin"})}


@app.post("/chat")
def chat(query: str, user=Depends(verify_token)):
    response = qa_chain(query)
    return {"response": response}