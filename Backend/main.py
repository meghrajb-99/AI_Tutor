from fastapi import FastAPI, UploadFile, File
from pydantic import BaseModel
import os

from backend.rag_pipeline import get_answer
from backend.ingest import ingest_pdf

app = FastAPI()

class Question(BaseModel):
    question: str

@app.get("/")
def home():
    return {"message": "AI Tutor Running 🚀"}

@app.post("/ask")
def ask(q: Question):
    answer = get_answer(q.question)
    return {"answer": answer}

@app.post("/ingest")
async def ingest(file: UploadFile = File(...)):
    file_path = f"backend/data/{file.filename}"

    with open(file_path, "wb") as f:
        f.write(await file.read())

    ingest_pdf(file_path)

    return {"message": "Document processed successfully!"}