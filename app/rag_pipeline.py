import os
from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from app.config import GROQ_API_KEY

VECTOR_PATH = "vectorstore"


# 🔹 Step 1: Create vector DB
def create_vectorstore():
    loader = TextLoader("data/financial_docs/data.txt")
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )

    split_docs = splitter.split_documents(docs)

    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    db = FAISS.from_documents(split_docs, embeddings)
    db.save_local(VECTOR_PATH)

    print("✅ Vector DB created")


# 🔹 Step 2: Load RAG pipeline
def load_qa_chain():
    embeddings = HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

    # ✅ IMPORTANT FIX (auto-create vectorstore)
    if not os.path.exists(VECTOR_PATH):
        print("⚠️ Vectorstore not found, creating...")
        create_vectorstore()

    db = FAISS.load_local(
        VECTOR_PATH,
        embeddings,
        allow_dangerous_deserialization=True
    )

    # 🔥 better retrieval
    retriever = db.as_retriever(search_kwargs={"k": 3})

    llm = ChatGroq(
        model="llama-3.1-8b-instant",
        groq_api_key=GROQ_API_KEY
    )

    prompt = ChatPromptTemplate.from_template(
        """You are a finance assistant.

Answer ONLY using the context below.
If answer is not in context, say "I don't know".

Context:
{context}

Question:
{question}
"""
    )

    def rag_chain(query):
        docs = retriever.invoke(query)

        if not docs:
            return "No relevant data found."

        context = "\n".join([doc.page_content for doc in docs])

        response = llm.invoke(
            prompt.format(context=context, question=query)
        )

        return response.content

    return rag_chain