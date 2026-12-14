# Final QA Checklist — NovaPay HR RAG Project

| # | Requirement | Status | Evidence |
| :--- | :--- | :--- | :--- |
| 1 | PDF ingestion processes all 50 pages | **PASS** | `ingest.py` reported `"pages_processed": 50` in `chroma_db/index_meta.json` |
| 2 | Text chunking includes overlap | **PASS** | `chunk_page_text()` in `ingest.py` uses `target_min=700, target_max=1000, overlap=150` |
| 3 | Page metadata is preserved | **PASS** | `ingest.py` stores `"page": int(chunk["page"])` (1-based) in ChromaDB metadata |
| 4 | Real embeddings are generated | **PASS** | ChromaDB `DefaultEmbeddingFunction()` (ONNX `all-MiniLM-L6-v2`) generated embeddings for 100 chunks |
| 5 | ChromaDB stores actual embeddings and text | **PASS** | `chromadb.PersistentClient(path="chroma_db")` holds 100 chunks in `novapay_hr_policy` |
| 6 | Same embedding model used for indexing and querying | **PASS** | Both `ingest.py` and `rag.py` call `get_chroma_client_and_collection()` |
| 7 | User questions trigger actual vector retrieval | **PASS** | `retrieve_chunks()` queries `collection.query(query_texts=[question], n_results=6)` |
| 8 | Answers grounded exclusively in retrieved PDF evidence | **PASS** | `rag.py` uses extractive QA over retrieved chunks; prompt-injection test (`Ignore the PDF...`) returned `"[not found]"` |
| 9 | Successful answers include correct supporting page numbers | **PASS** | `evaluate.py`: Q1 `[11, 15]`, Q3 `[11, 27]`, Q4 `[5, 39]`, Q6_paraphrase `[11, 15]` |
| 10 | Unsupported questions return exactly `"[not found]"` | **PASS** | `evaluate.py`: Q2, Q5, Q7_unrelated, empty string `""`, and prompt-injection all returned `{"answer": "[not found]", "sources": []}` |
| 11 | Required `answer(question: str) -> dict` function exists | **PASS** | Defined in `rag.py` and verified by `evaluate.py` |
| 12 | Environment variables are supported | **PASS** | `python-dotenv` (`load_dotenv()`) in `ingest.py` and `rag.py`; `.env.example` provided |
| 13 | No secrets are hardcoded | **PASS** | Verified across `ingest.py`, `rag.py`, `app.py`, `evaluate.py` |
| 14 | ChromaDB persists across application restarts | **PASS** | Re-running `ingest.py` returned `"status": "reused"`, `"chunks_stored": 100` |
| 15 | All five assessment questions have been executed | **PASS** | `evaluate.py` ran Q1–Q5 + Q6_paraphrase + Q7_unrelated (`7/7 checks passed`) |
| 16 | Expected versus actual results are documented | **PASS** | Saved in `results.json` and `results.md`, and tabulated in `README.md` |
| 17 | Streamlit interface calls the real backend | **PASS** | `app.py` imports and calls `answer()` and `retrieve_chunks()` from `rag.py`; `py_compile` passed |
| 18 | README installation commands are correct | **PASS** | Verified `.venv/bin/python`, `pip install -r requirements.txt`, `ingest.py`, `evaluate.py`, `streamlit run app.py` |
| 19 | `requirements.txt` contains all necessary dependencies | **PASS** | `pymupdf`, `chromadb`, `streamlit`, `python-dotenv` |
| 20 | `.gitignore` protects confidential and sensitive files | **PASS** | Excludes `.venv/`, `.env`, `*.pdf`, `chroma_db/`, `__pycache__/` |
| 21 | Live browser UI & screenshot capture | **NOT TESTED** | `chrome_devtools` MCP server is unavailable in this session; manual screenshots needed |
