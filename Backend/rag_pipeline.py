from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings

embedding = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

def get_vectorstore():
    vectordb = Chroma(
        persist_directory="backend/db",
        embedding_function=embedding
    )
    return vectordb


def get_answer(query):
    vectordb = get_vectorstore()
    docs = vectordb.similarity_search(query, k=3)

    context = " ".join([doc.page_content for doc in docs])

    if context:
        return f"Answer based on docs: {context[:500]}"
    else:
        return "No relevant information found."