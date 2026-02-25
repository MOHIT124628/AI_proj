from fastapi import Depends, FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
from dotenv import load_dotenv
import google.generativeai as genai
import fitz  # PyMuPDF for PDF reading
import logging
from auth import router as auth_router,get_current_user
from database import Base,engine

# Load environment variables
load_dotenv()

# Configure Gemini API key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise RuntimeError("GEMINI_API_KEY environment variable is missing")

genai.configure(api_key=api_key)

# Initialize FastAPI app
app = FastAPI()
Base.metadata.create_all(bind=engine)

# Allow frontend (React) to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include auth router
app.include_router(auth_router)

# Global variable for storing document content
document_text = ""

# Pydantic model for the question
class QueryRequest(BaseModel):
    question: str

# Upload endpoint
@app.post("/upload/")
async def upload_document(file: UploadFile = File(...)):
    global document_text

    if file.content_type not in ["text/plain", "application/pdf"]:
        raise HTTPException(status_code=400, detail="Only .txt or .pdf files are supported.")

    contents = await file.read()

    try:
        if file.content_type == "application/pdf":
            pdf_doc = fitz.open(stream=contents, filetype="pdf")
            text = "".join(page.get_text() for page in pdf_doc)
            document_text = text
        else:
            document_text = contents.decode("utf-8")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"File processing failed: {str(e)}")

    return {"message": "Document uploaded successfully."}

# Query endpoint
@app.post("/query/")
async def query_document(request: QueryRequest):
    global document_text
    if not document_text:
        raise HTTPException(status_code=400, detail="No document uploaded yet.")

    prompt = f"""
You are a helpful assistant. Use the document below to answer the user's question.

Document:
\"\"\"
{document_text}
\"\"\"

Question: {request.question}

Answer:
"""

    try:
        model = genai.GenerativeModel("gemini-1.5-flash")  # or use gemini-pro if preferred
        response = model.generate_content(prompt)
        answer = response.text.strip()
        return {"answer": answer}
    except Exception as e:
        logging.error(f"Gemini API error: {e}")
        raise HTTPException(status_code=500, detail="Error generating answer from Gemini API.")
