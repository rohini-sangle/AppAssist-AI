from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend.rag_engine import (
    initialize_vector_store,
    ask_question
)

from backend.ticket_classifier import classify_ticket
from backend.analytics import generate_analytics


BASE_DIR = Path(__file__).resolve().parent.parent

UPLOAD_DIR = BASE_DIR / "data" / "uploads"
FRONTEND_DIR = BASE_DIR / "frontend"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


app = FastAPI(
    title="AppAssist AI",
    description="AI-powered enterprise IT support assistant",
    version="1.0"
)


tickets = []


@app.on_event("startup")
def startup_event():

    initialize_vector_store()


class TicketRequest(BaseModel):

    description: str


@app.get("/api/health")
def health():

    return {
        "status": "running",
        "application": "AppAssist AI"
    }


@app.post("/api/tickets")
def create_ticket(request: TicketRequest):

    description = request.description.strip()

    if not description:

        raise HTTPException(
            status_code=400,
            detail="Ticket description cannot be empty"
        )

    # Classify the ticket
    classification = classify_ticket(description)

    try:

        # Pass detected application to RAG engine
        rag_result = ask_question(
            description,
            application=classification["application"]
        )

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail=f"AI service error: {str(error)}"
        )

    ticket = {
        "ticket_id": str(uuid4())[:8],
        "description": description,
        **classification,
        "answer": rag_result["answer"],
        "sources": rag_result["sources"]
    }

    tickets.append(ticket)

    return ticket


@app.get("/api/stats")
def statistics():

    return generate_analytics(tickets)


@app.get("/api/tickets")
def get_tickets():

    return tickets


@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):

    allowed = [".pdf", ".txt", ".docx"]

    extension = Path(file.filename).suffix.lower()

    if extension not in allowed:

        raise HTTPException(
            status_code=400,
            detail="Only PDF, TXT and DOCX files are supported"
        )

    content = await file.read()

    if not content:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty"
        )

    filename = f"{uuid4().hex}_{Path(file.filename).name}"

    destination = UPLOAD_DIR / filename

    destination.write_bytes(content)

    try:

        initialize_vector_store()

    except Exception as error:

        destination.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail=f"Document indexing failed: {str(error)}"
        )

    return {
        "message": "Document uploaded and indexed successfully",
        "filename": filename
    }


app.mount(
    "/",
    StaticFiles(directory=str(FRONTEND_DIR), html=True),
    name="frontend"
)