import streamlit as st
import re

from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import SentenceTransformerEmbeddings
from langchain_community.vectorstores import Chroma

# -------------------------------
# Page Config
# -------------------------------
st.set_page_config(page_title="AI Tutor - Exact PDF Answer", layout="wide")
st.title("🤖📚AI Tutor")

# -------------------------------
# Load Embedding
# -------------------------------
@st.cache_resource
def load_embedding():
    from langchain_community.embeddings import SentenceTransformerEmbeddings
    return SentenceTransformerEmbeddings(
        model_name="all-MiniLM-L6-v2"
    )

embedding = load_embedding()

# -------------------------------
# Vector DB
# -------------------------------
@st.cache_resource
def get_vectorstore():
    return Chroma(
        persist_directory="db",
        embedding_function=embedding,
        collection_name="pdf_collection"
    )

# -------------------------------
# Upload PDF
# -------------------------------
uploaded_file = st.file_uploader("📂 Upload your PDF", type="pdf")

if uploaded_file is not None and "processed" not in st.session_state:

    with open("temp.pdf", "wb") as f:
        f.write(uploaded_file.read())

    loader = PyPDFLoader("temp.pdf")
    raw_docs = loader.load()

    cleaned_docs = []

    for doc in raw_docs:
        text = doc.page_content

        # Fix line breaks
        text = text.replace("\n", " ")

        # Fix broken words like "te sting"
        text = re.sub(r'(\w)\s+(\w)', r'\1\2', text)

        # Remove extra spaces
        text = re.sub(r'\s+', ' ', text).strip()

        doc.page_content = text
        cleaned_docs.append(doc)

    # Chunking
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50
    )
    docs = text_splitter.split_documents(cleaned_docs)

    vectordb = get_vectorstore()

    try:
        vectordb._collection.delete(where={})
    except:
        pass

    vectordb.add_documents(docs)

    st.session_state.processed = True
    st.success("✅ PDF processed successfully!")

# -------------------------------
# Ask Question
# -------------------------------
query = st.text_input("💬 Enter your question about the PDF:")

if st.button("Get Answer"):

    vectordb = get_vectorstore()
    results = vectordb.similarity_search(query, k=10)

    paragraphs = []
    seen = set()

    for doc in results:
        text = doc.page_content

        # -------------------------------
        # CLEAN TEXT
        # -------------------------------
        text = text.replace("\n", " ")
        text = re.sub(r'(\w)\s+(\w)', r'\1\2', text)
        text = re.sub(r'\s+', ' ', text).strip()

        lower_text = text.lower()

        # -------------------------------
        # ❌ REMOVE NOISE / ADS
        # -------------------------------
        if "quality thought" in lower_text:
            continue
        if "facebook.com" in lower_text:
            continue
        if "email id" in lower_text:
            continue
        if "ph no" in lower_text:
            continue

        # -------------------------------
        # ❌ REMOVE WRONG TOPIC
        # -------------------------------
        if "integrity" in lower_text:
            continue

        # -------------------------------
        # ✅ STRICT MATCH: QUALITY DEFINITION
        # -------------------------------
        if "quality" in lower_text:

            # avoid duplicates
            if text not in seen:
                paragraphs.append(text)
                seen.add(text)

    # -------------------------------
    # FALLBACK
    # -------------------------------
    if not paragraphs:
        for doc in results[:2]:
            paragraphs.append(doc.page_content)

    # -------------------------------
    # FINAL OUTPUT
    # -------------------------------
    final_answer = " ".join(paragraphs)
    final_answer = re.sub(r'\s+', ' ', final_answer).strip()

    if final_answer:
        st.markdown("### ✅ Answer:")
        st.write(final_answer)
    else:
        st.warning("⚠️ Answer not found in PDF.")