from langchain.document_loaders import PyPDFLoader
from langchain.text_splitter import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import SentenceTransformerEmbeddings
import os

embedding = SentenceTransformerEmbeddings(model_name="all-MiniLM-L6-v2")

def ingest_pdf(file_path):
    loader = PyPDFLoader(file_path)
    docs = loader.load()

    splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    texts = splitter.split_documents(docs)

    vectordb = Chroma.from_documents(
        texts,
        embedding,
        persist_directory="backend/db"
    )

    vectordb.persist()