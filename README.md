# DocuMind

Enterprise Knowledge Assistant powered by Retrieval-Augmented Generation (RAG), LangGraph and local LLMs.

The planned application lets users upload PDF documents, ask questions, receive grounded answers, and inspect source citations.

## Current status

**PDF upload and text extraction implemented.**

The application exposes `GET /api/v1/health` and `POST /api/v1/documents/upload`, serves Swagger UI at `/docs`, and has automated tests in `backend/tests/test_health.py` and `backend/tests/test_documents.py`. PDF bytes are parsed with PyMuPDF; uploaded files are stored under `backend/data/uploads/` using generated UUID filenames.

Text chunking, embeddings, ChromaDB, Ollama generation, LangGraph orchestration, SQLite access, and the React UI are not implemented yet.

## Design decisions

- **Backend and frontend are separate top-level projects.** Python dependencies stay in `backend/requirements.txt`; frontend tooling will be added later under `frontend/`.
- **Configuration is separate from routing.** `Settings` in `core/config.py` supplies both FastAPI metadata and the health payload; `main.py` only initializes the app and registers routers.
- **The RAG pipeline gets its own package.** Each planned stage (`ingestion`, `chunking`, `embeddings`, `vectorstore`, `retrieval`, `generation`, `orchestration`) has a dedicated module to keep the implementation testable and replaceable.
- **SQLite access is isolated.** The `db`, `models`, and `schemas` packages will keep persistence and API contracts separate from RAG logic.
- **Runtime data is ignored by Git.** Uploaded PDFs and ChromaDB files belong in `backend/data/`; only `.gitkeep` placeholders are tracked.
- **PDF ingestion is isolated.** `rag/ingestion/pdf.py` works on bytes and returns structured page data; the upload router handles storage and HTTP validation. Tests redirect uploads to `tmp_path`.
- **No paid APIs are planned.** The stack is intended to run locally with Ollama and Sentence Transformers.
- **Tests will be added with each backend feature.** `backend/tests/` is reserved for the pytest suite.

## Proposed structure

```text
documind/
├── README.md
├── .gitignore
├── backend/
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py          # FastAPI initialization and router registration
│   │   ├── api/v1/
│   │   │   ├── documents.py # POST /api/v1/documents/upload
│   │   │   └── health.py    # GET /api/v1/health
│   │   ├── core/
│   │   │   └── config.py    # application settings
│   │   ├── db/              # future SQLite connection and helpers
│   │   ├── models/          # future persistence models
│   │   ├── rag/
│   │   │   ├── chunking/
│   │   │   ├── embeddings/
│   │   │   ├── generation/
│   │   │   ├── ingestion/
│   │   │   │   └── pdf.py    # PyMuPDF text extraction
│   │   │   ├── orchestration/
│   │   │   ├── retrieval/
│   │   │   └── vectorstore/
│   │   ├── schemas/
│   │   │   └── documents.py # upload response models
│   │   └── services/        # future application service layer
│   ├── data/
│   │   ├── chroma/          # ignored ChromaDB persistence directory
│   │   └── uploads/         # ignored uploaded PDF directory
│   └── tests/
│       ├── __init__.py
│       ├── test_documents.py # ingestion and upload tests
│       └── test_health.py   # health endpoint and docs tests
└── frontend/
    ├── public/              # future static assets
    └── src/
        ├── api/             # future backend client
        ├── assets/
        ├── components/
        ├── hooks/
        ├── pages/
        └── styles/
```

Empty directories are represented by `.gitkeep` files so the structure is preserved in Git.

## Setup

Frontend dependencies are intentionally not installed at this stage because no `package.json` has been created yet.

Backend dependencies can be installed into a virtual environment:

```bash
python -m venv .venv
```

Use `python3` instead of `python` if your system does not provide the `python` alias.

Activate the environment:

```bash
# Git Bash / WSL / Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Then install and validate dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip check
```

## Verify the backend

From the project root with the virtual environment activated:

```bash
python --version
python -m pytest -v backend/tests
python -m compileall -q backend/app backend/tests
```

Start the API from the backend directory:

```bash
cd backend
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then open:

- `http://127.0.0.1:8000/api/v1/health`
- `http://127.0.0.1:8000/docs`
- `http://127.0.0.1:8000/openapi.json`

The health response should be `{"app":"DocuMind","status":"healthy","version":"1.0.0"}`.

Test an upload from Swagger UI (`POST /api/v1/documents/upload`) or with curl:

```bash
curl -F "file=@/path/to/report.pdf;filename=report.pdf;type=application/pdf" \
  http://127.0.0.1:8000/api/v1/documents/upload
```

The response contains document metadata and per-page character counts, but not the extracted text.

Use `python3` instead of `python` if your system does not provide the `python` alias.

## Planned feature order

Feature work will proceed one step at a time, with tests added for each backend feature:

1. FastAPI application skeleton and health endpoint — completed
2. PDF upload and text extraction — completed
3. SQLite metadata layer
4. Text chunking
5. Sentence Transformer embeddings
6. ChromaDB storage and retrieval
7. Ollama answer generation with citations
8. LangGraph orchestration
9. Chat API with conversation storage
10. React/Vite frontend

Each feature will be implemented, tested, and reviewed before the next one begins.
