# DocuMind

Enterprise Knowledge Assistant powered by Retrieval-Augmented Generation (RAG), LangGraph and local LLMs.

The planned application lets users upload PDF documents, ask questions, receive grounded answers, and inspect source citations.

## Current status

**Project structure initialization only.**

No application features are implemented yet. Specifically, there is no PDF ingestion, text chunking, embedding generation, ChromaDB integration, LangGraph orchestration, Ollama generation, FastAPI endpoint, SQLite access, or React UI.

This stage exists to establish a clean modular layout before feature work begins.

## Design decisions

- **Backend and frontend are separate top-level projects.** Python dependencies stay in `backend/requirements.txt`; frontend tooling will be added later under `frontend/`.
- **The RAG pipeline gets its own package.** Each planned stage (`ingestion`, `chunking`, `embeddings`, `vectorstore`, `retrieval`, `generation`, `orchestration`) has a dedicated module to keep the implementation testable and replaceable.
- **SQLite access is isolated.** The `db`, `models`, and `schemas` packages will keep persistence and API contracts separate from RAG logic.
- **Runtime data is ignored by Git.** Uploaded PDFs and ChromaDB files belong in `backend/data/`, which contains only `.gitkeep` placeholders for now.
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
│   │   ├── api/v1/          # future FastAPI routers
│   │   ├── core/            # future configuration/settings
│   │   ├── db/              # future SQLite connection and helpers
│   │   ├── models/          # future persistence models
│   │   ├── rag/
│   │   │   ├── chunking/
│   │   │   ├── embeddings/
│   │   │   ├── generation/
│   │   │   ├── ingestion/
│   │   │   ├── orchestration/
│   │   │   ├── retrieval/
│   │   │   └── vectorstore/
│   │   ├── schemas/         # future API request/response schemas
│   │   └── services/        # future application service layer
│   ├── data/
│   │   ├── chroma/          # ignored ChromaDB persistence directory
│   │   └── uploads/         # ignored uploaded PDF directory
│   └── tests/               # future pytest suite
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

## Verify the initialization

```bash
python --version  # or python3 --version
node --version
npm --version

find backend frontend \( -type f -o -type d \) | sort

python -m compileall -q backend/app
python -m pytest --version

git status --short --untracked-files=all -- .
```

`find` should show the planned folders plus `__init__.py` and `.gitkeep` placeholder files. `compileall` validates that the placeholder Python packages are syntactically valid. `pytest --version` confirms the test runner is available; there are no test cases yet because no backend feature has been implemented. The scoped `git status` lists only files under this project even though the enclosing Git repository root is the parent user directory.

## Planned feature order

Feature work will proceed one step at a time, with tests added for each backend feature:

1. FastAPI application skeleton and health endpoint
2. SQLite metadata layer
3. PDF ingestion and validation
4. Text chunking
5. Sentence Transformer embeddings
6. ChromaDB storage and retrieval
7. Ollama answer generation with citations
8. LangGraph orchestration
9. Chat API with conversation storage
10. React/Vite frontend

Each feature will be implemented, tested, and reviewed before the next one begins.
