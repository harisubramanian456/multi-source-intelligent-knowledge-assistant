# Multi-Source Intelligent Knowledge Assistant

An advanced Retrieval-Augmented Generation (RAG) application that transforms information from multiple document formats into an intelligent, searchable knowledge assistant.

The system combines advanced document processing, hybrid retrieval, reciprocal rank fusion, cross-encoder reranking, and Google Gemini to generate context-aware answers with source citations.

## Overview

The Multi-Source Intelligent Knowledge Assistant allows users to upload documents and ask natural-language questions about their content.

Instead of relying only on traditional vector similarity search, this application combines semantic and keyword-based retrieval to improve relevant document discovery.

**Key capabilities:**
- Multi-format document ingestion (PDF, DOCX, TXT).
- Document cleaning and structure-aware chunking.
- Semantic and contextual chunk enrichment.
- Sentence Transformer embeddings.
- Persistent vector storage with ChromaDB.
- Hybrid retrieval using dense search and BM25.
- Reciprocal Rank Fusion (RRF).
- Cross-encoder reranking.
- Gemini-powered answer generation.
- Source-aware answers and citations.
- RAG evaluation and LLM-as-a-Judge.
- FastAPI backend and Streamlit frontend.

## Architecture

```mermaid
flowchart TD
    A[PDF / DOCX / TXT Documents] --> B[Document Ingestion]
    B --> C[Text Extraction and Cleaning]
    C --> D[Advanced Chunking]
    D --> E[Chunk Enrichment]
    E --> F[Embedding Generation]
    F --> G[(ChromaDB)]

    H[User Question] --> I[Dense Retrieval]
    H --> J[BM25 Retrieval]

    G --> I
    I --> K[Hybrid Retrieval]
    J --> K

    K --> L[Reciprocal Rank Fusion]
    L --> M[Cross-Encoder Reranking]
    M --> N[Relevant Context]
    N --> O[Google Gemini]
    O --> P[Answer with Citations]

    Q[Streamlit Frontend] --> R[FastAPI Backend]
    R --> B
    R --> H
    P --> R
    R --> Q
```

## Technology Stack

| Component | Technologies |
|---|---|
| Programming Language | Python |
| LLM | Google Gemini |
| Embeddings | Sentence Transformers |
| Orchestration | LangChain |
| Vector Database | ChromaDB |
| Keyword Retrieval | BM25 |
| Hybrid Ranking | Reciprocal Rank Fusion |
| Reranking | Cross-Encoder |
| Backend | FastAPI |
| Frontend | Streamlit |
| Evaluation | Custom RAG Evaluation, LLM-as-a-Judge |
| Dependency Management | uv |

## RAG Pipeline

### 1. Document Ingestion
Supports:
- PDF
- DOCX
- TXT

Documents are loaded and processed to extract their textual content and metadata.

### 2. Document Processing
- Text cleaning and normalization.
- Structure-aware chunking.
- Semantic chunking.
- Contextual chunk enrichment.
- Metadata preservation.

### 3. Embedding Generation
Uses Sentence Transformers to convert document chunks into dense vector representations.

### 4. Vector Storage
Stores document embeddings and associated metadata in ChromaDB for persistent retrieval.

### 5. Hybrid Retrieval
Combines two retrieval strategies:

- **Dense Retrieval:** Finds semantically similar content using embeddings.
- **Sparse Retrieval:** Uses BM25 to identify keyword-relevant content.

### 6. Reciprocal Rank Fusion
Combines ranked results from dense and sparse retrieval to create a unified ranking.

### 7. Cross-Encoder Reranking
Re-evaluates retrieved document chunks against the user query and selects the most relevant context.

### 8. Answer Generation
Google Gemini generates responses using retrieved context and provides source citations.

## Evaluation

The application includes a synthetic evaluation dataset containing 25 questions.

Evaluation covers retrieval quality, answer quality, citation validity, and LLM-based judging.

### Evaluation Results

| Metric | Result |
|---|---:|
| Test Questions | 25 |
| Precision@4 | 0.60 |
| Recall@4 | 1.00 |
| Mean Reciprocal Rank (MRR) | 1.00 |
| Answer Token Precision | 0.7801 |
| Answer Token Recall | 0.9307 |
| Answer Token F1 | 0.8398 |
| Citation Precision | 1.00 |
| Faithfulness (LLM Judge) | 5/5 |
| Answer Relevance (LLM Judge) | 5/5 |
| Correctness (LLM Judge) | 5/5 |

*Note: These results are from the project's synthetic evaluation dataset, not a production benchmark. LLM-as-a-Judge scores are model-based assessments.*

## Project Structure

```text
multi-source-intelligent-knowledge-assistant/
â”‚
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ routes/
â”‚   â”œâ”€â”€ schemas/
â”‚   â””â”€â”€ services/
â”‚
â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ ingestion/
â”‚   â”œâ”€â”€ chunking/
â”‚   â”œâ”€â”€ embeddings/
â”‚   â”œâ”€â”€ vectorstore/
â”‚   â”œâ”€â”€ retrieval/
â”‚   â”œâ”€â”€ generation/
â”‚   â”œâ”€â”€ evaluation/
â”‚   â””â”€â”€ utils/
â”‚
â”œâ”€â”€ data/
â”‚   â”œâ”€â”€ documents/
â”‚   â”œâ”€â”€ synthetic_documents/
â”‚   â””â”€â”€ evaluation/
â”‚
â”œâ”€â”€ reports/
â”‚
â”œâ”€â”€ streamlit_app.py
â”œâ”€â”€ main.py
â”œâ”€â”€ run_evaluation.py
â”œâ”€â”€ run_synthetic_evaluation.py
â”‚
â”œâ”€â”€ .env.example
â”œâ”€â”€ .gitignore
â”œâ”€â”€ pyproject.toml
â”œâ”€â”€ requirements.txt
â””â”€â”€ uv.lock
```

## Getting Started

### Prerequisites

- Python 3.12 or later.
- uv package manager.
- Google Gemini API key.

### 1. Clone the Repository

```bash
git clone https://github.com/harisubramanian456/multi-source-intelligent-knowledge-assistant.git

cd multi-source-intelligent-knowledge-assistant
```

### 2. Create the Virtual Environment and Install Dependencies

```bash
uv sync
```

### 3. Configure Environment Variables

Create your `.env` file from the example.

Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

Add your Gemini API key to `.env`:

```env
GEMINI_API_KEY=your_gemini_api_key

GEMINI_MODEL=gemini-2.5-flash

EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

CHROMA_DB_PATH=data/chroma_db

COLLECTION_NAME=knowledge_assistant

RETRIEVAL_TOP_K=10

RERANK_TOP_K=4
```

**Important:** Never commit your actual `.env` file or expose your API key.

### 4. Start the FastAPI Backend

```bash
uv run uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

### 5. Start the Streamlit Frontend

Open another terminal in the project directory:

```bash
uv run streamlit run streamlit_app.py
```

The Streamlit application will be available at the local URL displayed in your terminal.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API status |
| GET | `/health` | Health check |
| POST | `/chat` | Ask questions about indexed documents |
| POST | `/documents/upload` | Upload and automatically ingest a document |
| POST | `/documents/ingest` | Trigger document ingestion |
| GET | `/documents` | List indexed documents |
| GET | `/documents/uploaded` | List uploaded documents |

## Running Evaluation

Run the synthetic RAG evaluation:

```bash
uv run python run_synthetic_evaluation.py
```

The evaluation report is saved to:

```text
reports/synthetic_rag_evaluation_report.json
```

## Key Concepts Demonstrated

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation (RAG).
- Advanced document chunking.
- Contextual retrieval.
- Dense and sparse retrieval.
- BM25 algorithm.
- Reciprocal Rank Fusion.
- Cross-encoder reranking.
- Vector databases.
- Prompt engineering.
- Source-grounded answer generation.
- RAG evaluation.
- LLM-as-a-Judge.
- REST API development.

## Future Improvements

- Conversational memory.
- Docker containerization.
- Cloud deployment.
- Authentication and user management.
- Advanced monitoring and observability.
- Expanded evaluation datasets and benchmarking.

## Author

**Hari Subramanian**

GitHub: [harisubramanian456](https://github.com/harisubramanian456)

Project Repository: [Multi-Source Intelligent Knowledge Assistant](https://github.com/harisubramanian456/multi-source-intelligent-knowledge-assistant)

---
## Application Screenshots

### Nexs AI Dashboard

The main dashboard displays the system status, indexed documents, total chunks, and AI engine.

![Nexs AI Dashboard](screenshots/nexus-dashboard.png)

### AI Assistant and Document Management

Upload PDF, DOCX, and TXT documents, explore the knowledge base, and ask questions to receive context-aware answers.

![Nexs AI Assistant](screenshots/nexus-assistant.png)

If you find this project interesting, consider giving the repository a star!


