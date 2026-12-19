import os
import requests

from pathlib import Path
from dotenv import load_dotenv

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma

from backend.document_processor import load_knowledge_base


# Load environment variables
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_DIR = BASE_DIR / "knowledge_base"
UPLOAD_DIR = BASE_DIR / "data" / "uploads"
DB_DIR = BASE_DIR / "data" / "chroma_db"

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DB_DIR.mkdir(parents=True, exist_ok=True)


# Initialize Hugging Face Embeddings
embeddings = HuggingFaceEmbeddings(
    model_name="BAAI/bge-small-en-v1.5",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)

vector_store = None

COLLECTION_NAME = "appassist_knowledge"

RELEVANCE_THRESHOLD = 0.50

APPLICATION_FILES = {
    "HRMS": "hrms.txt",
    "CRM": "crm.txt",
    "PAYROLL": "payroll.txt",
    "ERP": "erp.txt"
}


# Initialize Vector Database
def initialize_vector_store():

    global vector_store

    documents = load_knowledge_base(KNOWLEDGE_DIR)

    uploaded_documents = load_knowledge_base(UPLOAD_DIR)

    documents.extend(uploaded_documents)

    if not documents:
        raise ValueError("No documents found in knowledge base")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=80
    )

    chunks = splitter.split_documents(documents)

    # Delete previous collection
    if vector_store is not None:

        vector_store.delete_collection()
        vector_store = None

    else:

        existing_store = Chroma(
            collection_name=COLLECTION_NAME,
            embedding_function=embeddings,
            persist_directory=str(DB_DIR)
        )

        existing_store.delete_collection()

    # Create fresh vector database
    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=str(DB_DIR),
        collection_name=COLLECTION_NAME
    )

    print(
        f"Successfully indexed {len(chunks)} document chunks"
    )


# Retrieve Relevant Documents
def retrieve_documents(question, application="Other"):

    if vector_store is None:
        raise RuntimeError("Vector database is not initialized")

    # Retrieve more candidates before filtering
    results = vector_store.similarity_search_with_relevance_scores(
        question,
        k=10
    )

    # Remove low-relevance results
    relevant = [
        (document, score)
        for document, score in results
        if score >= RELEVANCE_THRESHOLD
    ]

    # Apply application-aware filtering
    expected_file = APPLICATION_FILES.get(application.upper())

    if expected_file:

        matching_documents = []
        uploaded_documents = []

        for document, score in relevant:

            source = document.metadata.get("source", "Unknown")

            filename = Path(str(source)).name.lower()

            if filename == expected_file:
                matching_documents.append((document, score))

            elif filename not in APPLICATION_FILES.values():
                # Keep uploaded documents eligible
                uploaded_documents.append((document, score))

        # Keep matching application documents.
        # Also allow uploaded documents when they are
        # sufficiently close in relevance to the best match.
        if matching_documents:

            best_score = max(
                score for _, score in matching_documents
            )

            relevant_uploads = [
                (document, score)
                for document, score in uploaded_documents
                if score >= best_score - 0.10
            ]

            relevant = matching_documents + relevant_uploads

        else:
            # If no matching application document exists,
            # allow relevant uploaded documents to be searched.
            relevant = uploaded_documents

    print(
        f"Application: {application} | "
        f"Retrieved: {len(relevant)} relevant documents"
    )

    for document, score in relevant:

        print(
            f"Source: {document.metadata.get('source')}, "
            f"Relevance: {score:.3f}"
        )

    return relevant


# Generate Answer Using Llama
def generate_answer(question, context):

    account_id = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    api_token = os.getenv("CLOUDFLARE_API_TOKEN")

    model = os.getenv(
        "LLM_MODEL",
        "@cf/meta/llama-3.3-70b-instruct-fp8-fast"
    )

    if not account_id or not api_token:
        raise ValueError("Cloudflare credentials are missing")

    url = (
        f"https://api.cloudflare.com/client/v4/accounts/"
        f"{account_id}/ai/v1/chat/completions"
    )

    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json"
    }

    system_prompt = """
You are AppAssist AI, an enterprise IT support assistant.

Rules:
1. Answer only using the supplied company documentation.
2. Do not invent troubleshooting instructions.
3. If the context does not contain the answer,
   clearly say that the issue needs human support.
4. Never request passwords, OTPs or confidential credentials.
5. Give clear, numbered troubleshooting steps.
6. Be concise and professional.
"""

    user_prompt = f"""
COMPANY DOCUMENTATION:

{context}

EMPLOYEE QUESTION:

{question}

Provide a helpful answer using only the documentation.
"""

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": system_prompt
            },
            {
                "role": "user",
                "content": user_prompt
            }
        ],
        "temperature": 0.2,
        "max_tokens": 400
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=90
    )

    response.raise_for_status()

    result = response.json()

    return result["choices"][0]["message"]["content"]


# Main RAG Question Answering Function
def ask_question(question, application="Other"):

    retrieved = retrieve_documents(
        question,
        application
    )

    # Handle queries without relevant documents
    if not retrieved:

        return {
            "answer": (
                "I could not find sufficiently relevant "
                "information in the company knowledge base. "
                "Please escalate this ticket to IT support."
            ),
            "sources": []
        }

    context_parts = []

    unique_sources = {}

    # Prepare context and remove duplicate sources
    for document, score in retrieved:

        context_parts.append(document.page_content)

        source = document.metadata.get(
            "source", "Unknown"
        )

        page = document.metadata.get(
            "page", "Not available"
        )

        key = (source, page)

        if (
            key not in unique_sources
            or score > unique_sources[key]["relevance"]
        ):

            unique_sources[key] = {
                "document": source,
                "page": page,
                "relevance": round(float(score), 3)
            }

    context = "\n\n".join(context_parts)

    sources = list(unique_sources.values())

    answer = generate_answer(question, context)

    return {
        "answer": answer,
        "sources": sources
    }