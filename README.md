# Corporate HR, Compensation & Benefits Policy Assistant — NovaPay

## 1. Problem Statement
Employees and HR teams frequently need fast, accurate answers from lengthy corporate policy manuals. Manually searching a 50-page HR, compensation, and benefits handbook is time-consuming and error-prone, while generic AI chatbots risk hallucinating policies or leaking confidential internal documents to external APIs.

## 2. Project Objectives
- Build a **local-first Retrieval-Augmented Generation (RAG)** assistant grounded exclusively in `novapay_global_hr_manual_50p.pdf` (50 pages).
- Preserve **1-based PDF page numbers** and cite supporting pages with every answer.
- Return exactly `"[not found]"` with an empty sources list when a question is unsupported by the handbook.
- Persist vector embeddings in **ChromaDB** and rebuild the index only when the PDF's SHA-256 hash changes.
- Provide a clean, corporate **Streamlit** interface for interactive querying.

## 3. Knowledge Source
- **File:** `novapay_global_hr_manual_50p.pdf` (50 pages)
- **Scope:** Exclusive knowledge source; no external knowledge, internet search, or hardcoded answers are used.

## 4. Technology Stack
- **Language:** Python 3.14.3 (compatible with Python 3.11+)
- **PDF Extraction:** PyMuPDF (`pymupdf`)
- **Vector Database:** ChromaDB (`chromadb.PersistentClient`)
- **Embeddings:** ChromaDB default ONNX `all-MiniLM-L6-v2` (no PyTorch required)
- **Answer Generation:** Extractive Question-Answering fallback over retrieved PDF passages (with optional local Ollama support if `ollama` is installed and running)
- **Web Interface:** Streamlit (`streamlit`)
- **Configuration:** `python-dotenv`

## 5. RAG Architecture
```mermaid
flowchart LR
    A["PDF (50 Pages)"] --> B["Text Extraction (PyMuPDF)"]
    B --> C["Page-Aware Chunking (700-1000 chars, 150 overlap)"]
    C --> D["Embeddings (ONNX all-MiniLM-L6-v2)"]
    D --> E["Persistent ChromaDB (chroma_db/)"]
    F["User Question"] --> G["Question Embedding (ONNX all-MiniLM-L6-v2)"]
    G --> H["Semantic Retrieval (Top-K=6, L2 Distance)"]
    E --> H
    H --> I["Grounded Answer Generation (Extractive QA / Ollama)"]
    I --> J["Answer + Supporting Page Numbers"]
```

## 6. How It Works (Beginner-Friendly Overview)
- **PDF Ingestion (`ingest.py`):** Opens `novapay_global_hr_manual_50p.pdf` with PyMuPDF and extracts text page-by-page.
- **Page Metadata Preservation:** Each chunk stores `{"source": "novapay_global_hr_manual_50p.pdf", "page": <1-based page>, "chunk_index": <idx>}`.
- **Chunk Size & Overlap:** Text is split into sentence-aware chunks of ~700–1000 characters with a ~150-character overlap to preserve context across boundaries.
- **Embedding Generation:** ChromaDB's built-in ONNX `all-MiniLM-L6-v2` model converts each chunk into a dense vector.
- **ChromaDB Implementation:** `PersistentClient(path="chroma_db")` stores vectors, documents, IDs (`p01_c0000`, etc.), and metadata in collection `novapay_hr_policy`.
- **Semantic Similarity Retrieval:** `rag.py` embeds the user question with the exact same ONNX model and queries the top `TOP_K=6` chunks by L2 distance, filtering out chunks above `SIMILARITY_THRESHOLD=1.35`.
- **Grounded Answer Generation:** Because `ollama` is not installed in this environment, `rag.py` uses its **extractive QA fallback**, ranking sentences from retrieved chunks by query-keyword overlap and semantic rank. (If Ollama is installed and running locally, it automatically uses it.)
- **Not-Found Handling:** If no chunks pass `SIMILARITY_THRESHOLD` or no sentences match the query keywords, `answer()` returns `{"answer": "[not found]", "sources": []}`.
- **Database Persistence:** `ingest.py` writes a SHA-256 hash to `chroma_db/index_meta.json`. Subsequent runs reuse the persisted database (`status: "reused"`) without re-embedding unless the PDF changes.
- **Environment Variables:** Configuration (`PDF_PATH`, `CHROMA_DB_DIR`, `TOP_K`, `SIMILARITY_THRESHOLD`, `OLLAMA_BASE_URL`, `OLLAMA_MODEL`) is loaded via `python-dotenv` from `.env`.

## 7. Project Folder Structure
```text
NovaPay-HR-RAG/
├── novapay_global_hr_manual_50p.pdf
├── ingest.py
├── rag.py
├── app.py
├── evaluate.py
├── questions.json
├── results.json
├── results.md
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── VIVA.md
├── chroma_db/
└── screenshots/
```

## 8. Installation & Execution (macOS)
```bash
# 1. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env

# 4. Run PDF ingestion (creates/updates chroma_db/)
python ingest.py

# 5. Run evaluation suite
python evaluate.py

# 6. Launch Streamlit UI
python -m streamlit run app.py
```

## 9. Required Function: `answer(question: str) -> dict`
Defined in `rag.py`:
- **Input:** `question: str`
- **Output:** `{"answer": str, "sources": list}`
- **Supported questions:** Returns the grounded answer string and a sorted list of unique 1-based supporting PDF page numbers.
- **Unsupported questions:** Returns `{"answer": "[not found]", "sources": []}`.

## 10. Assessment Questions & Evaluation Results (`evaluate.py`)
All 5 mandatory assessment questions (plus 1 paraphrased and 1 unrelated check) were executed against the persisted 100-chunk ChromaDB index (`DB Status: reused`). **Result: 7/7 checks passed.**

| ID | Question | Expected Answer | Actual Generated Answer (Summary) | Supporting Pages | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Q1** | What is the cliff period and total vesting schedule for Employee Stock Ownership Plans (ESOPs) granted to Band-3 engineers? | 1-year (12-month) cliff period (25% vests) and 4-year (48-month) total vesting schedule. | Extracted Section 3.1: 1-year (12-month) cliff period (25% vests), 4-year (48-month) total vesting schedule. | `[11, 15]` | **PASS** |
| **Q2** | Which items are listed on the 4th-floor cafeteria lunch menu for this Friday? | `[not found]` | `[not found]` | `[]` | **PASS** |
| **Q3** | What is the maximum daily hotel-lodging reimbursement limit, in USD, for employee business travel to Tier-1 international cities? | `$350 USD per night.` | Extracted Section 6.2: maximum daily hotel lodging reimbursement cap is `$350 USD per night`. | `[11, 27]` | **PASS** |
| **Q4** | How many weeks of paid paternity leave are full-time employees entitled to, and within what period after the child's birth must the leave be taken? | 6 weeks (30 working days) within 6 months (26 weeks) of birth/adoption. | Extracted Section 8.4: 6 weeks (30 working days) of 100% paid paternity leave within 6 months (26 weeks). | `[5, 39]` | **PASS** |
| **Q5** | What annual percentage rate (APR) is charged on NovaPay's consumer gold credit card? | `[not found]` | `[not found]` | `[]` | **PASS** |
| **Q6_paraphrase** | For Band-3 engineers receiving ESOP equity grants, how long is the cliff and the full vesting period? | 1-year (12-month) cliff and 4-year (48-month) total vesting schedule. | Extracted Section 3.1: 1-year (12-month) cliff period and 4-year (48-month) total vesting schedule. | `[11, 15]` | **PASS** |
| **Q7_unrelated** | What is the boiling point of water at sea level in Celsius? | `[not found]` | `[not found]` | `[]` | **PASS** |

## 11. Screenshots
Place UI screenshots in `screenshots/` after running `python -m streamlit run app.py` (e.g., `screenshots/chat_supported.png`, `screenshots/chat_not_found.png`).

## 12. Security & Privacy
- **No Hardcoded Secrets:** All configuration is read from `.env` via `python-dotenv`.
- **Confidential PDF Handling:** `*.pdf`, `.env`, `.venv/`, and `chroma_db/` are excluded in `.gitignore`.
- **Local-Only Processing:** No PDF content is sent to external cloud APIs.

## 13. Limitations & Future Improvements
- **Extractive Fallback:** Without a local LLM (e.g., Ollama), answers are extracted verbatim from top-scoring sentences rather than synthesized or paraphrased.
- **Future Improvements:** Install Ollama with a local model (e.g., `llama3.2`) for natural-language synthesis, and add hybrid BM25 + dense retrieval for even tighter keyword precision.

## 14. Conclusion
The NovaPay HR Policy Assistant successfully demonstrates a grounded, privacy-preserving RAG pipeline over a 50-page corporate manual, achieving **7/7** on the evaluation suite with accurate page citations and reliable `"[not found]"` handling.

## 15. Reproducing on Another Computer
1. Clone/copy the repository and place `novapay_global_hr_manual_50p.pdf` in the project root.
2. Follow **Section 8 (Installation & Execution)** to create `.venv`, install `requirements.txt`, run `ingest.py`, and launch `app.py`.
