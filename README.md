# AppAssist AI – Enterprise IT Support Assistant

An AI-powered IT support assistant that helps employees resolve common enterprise application issues using Retrieval-Augmented Generation (RAG).

## Overview

AppAssist AI is designed to simplify internal IT support by analyzing employee support tickets, identifying the relevant application and issue category, and retrieving troubleshooting instructions from company documentation.

It uses a RAG pipeline to retrieve relevant information from a knowledge base and generates context-aware responses using Llama 3.3.

If relevant documentation is unavailable, the system recommends escalating the ticket to human IT support.

## Key Features

- **Ticket Classification:** Identifies the application, issue category, and priority using rule-based classification.
- **RAG-Based Question Answering:** Retrieves relevant information from company support documents.
- **AI-Powered Responses:** Uses Llama 3.3 to generate documentation-grounded troubleshooting suggestions.
- **Source References:** Displays the documents used to generate an answer.
- **Document Upload:** Supports uploading PDF, TXT, and DOCX support documents.
- **Human Escalation:** Recommends escalation when relevant information is unavailable.
- **Ticket Analytics:** Displays basic ticket statistics.

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Backend | FastAPI |
| Frontend | HTML, CSS, JavaScript |
| LLM | Llama 3.3 |
| LLM API | Cloudflare Workers AI |
| Embeddings | Hugging Face – BGE Small |
| RAG Framework | LangChain |
| Vector Database | ChromaDB |
| Document Processing | PyPDF, python-docx |
| Data Handling | Python |

## RAG Workflow

1. Load company support documents.
2. Extract text from the documents.
3. Split documents into smaller text chunks.
4. Generate embeddings using the BGE embedding model.
5. Store document embeddings in ChromaDB.
6. Convert the employee's question into an embedding.
7. Retrieve relevant document chunks using similarity search.
8. Pass the retrieved context to Llama 3.3.
9. Generate a context-aware answer based on the available documentation.
10. Display the answer with source references.

## Supported Applications

The initial knowledge base includes sample support documentation for:

- HRMS
- CRM
- Payroll
- ERP

Additional support documents can be uploaded through the application.

## Project Structure

```text
AppAssist-AI/
│
├── backend/
│   ├── main.py
│   ├── rag_engine.py
│   ├── document_processor.py
│   ├── ticket_classifier.py
│   └── analytics.py
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── knowledge_base/
│   ├── hrms.txt
│   ├── crm.txt
│   ├── payroll.txt
│   └── erp.txt
│
├── data/
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/rohini-sangle/AppAssist-AI.git
cd AppAssist-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Cloudflare credentials:

```env
CLOUDFLARE_ACCOUNT_ID=your_account_id
CLOUDFLARE_API_TOKEN=your_api_token
LLM_MODEL=@cf/meta/llama-3.3-70b-instruct-fp8-fast
```

You need valid Cloudflare Workers AI credentials to generate LLM responses.

**Note:** Never upload your actual `.env` file or API credentials to GitHub.

### 5. Run the Application

```bash
python -m uvicorn backend.main:app --reload
```

Open the application in your browser:

```text
http://127.0.0.1:8000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Checks application status |
| POST | `/api/tickets` | Submits and analyzes a support ticket |
| GET | `/api/tickets` | Retrieves submitted tickets |
| GET | `/api/stats` | Retrieves ticket analytics |
| POST | `/api/upload` | Uploads and indexes support documents |

## Future Improvements

- Machine learning-based ticket classification.
- User authentication and role-based access.
- Persistent ticket storage using a relational database.
- Improved retrieval evaluation and relevance tuning.
- Deployment using Docker and a cloud platform.
- Advanced ticket analytics and reporting.

## Project Limitations

- Ticket classification currently uses keyword-based rules.
- Ticket records and analytics are stored in application memory and reset when the backend restarts.
- AI response quality depends on the retrieved documentation and LLM availability.
- The project is a functional prototype, not a production-ready enterprise support system.

## Author

**Rohini Sangle**

AI & ML Graduate
