# Viva Questions & Answers — NovaPay HR RAG Project

**1. What is RAG (Retrieval-Augmented Generation)?**
RAG is a technique that retrieves relevant passages from a private document database (here, `novapay_global_hr_manual_50p.pdf`) and uses only those passages to answer a user's question, reducing hallucinations.

**2. Why did you use PyMuPDF instead of other PDF libraries?**
PyMuPDF (`pymupdf`) is fast, lightweight, and preserves page boundaries cleanly so we can record exact 1-based page numbers for every chunk.

**3. How do you preserve page numbers in your chunks?**
`ingest.py` extracts text one page at a time (`page_index + 1`) and stores `"page"` in each chunk's ChromaDB metadata dictionary.

**4. Why do you use 700–1000 character chunks with 150-character overlap?**
Chunks of 700–1000 characters keep related policy sentences together without diluting the embedding vector, while the 150-character overlap prevents important context from being cut off at chunk boundaries.

**5. Which embedding model did you use and why?**
ChromaDB's default ONNX `all-MiniLM-L6-v2` model. It runs locally on CPU without requiring PyTorch, keeping installation fast and lightweight.

**6. Why must the same embedding model be used for ingestion and retrieval?**
Embeddings from different models live in different vector spaces. Using the exact same model ensures question vectors and document chunk vectors can be compared meaningfully.

**7. How does ChromaDB store the data persistently?**
`chromadb.PersistentClient(path="chroma_db")` saves the vector index, text documents, IDs, and metadata to disk in `chroma_db/` so they survive restarts.

**8. How do you avoid re-indexing the PDF on every run?**
`ingest.py` computes a SHA-256 hash of the PDF and saves it in `chroma_db/index_meta.json`. On subsequent runs, if the hash matches and the collection is non-empty, it reuses the existing database.

**9. How does semantic retrieval work in `rag.py`?**
`rag.py` embeds the user's question, queries ChromaDB for the top `TOP_K=6` closest chunks using L2 distance, and filters out chunks whose distance exceeds `SIMILARITY_THRESHOLD=1.35`.

**10. How does your system answer questions without an external LLM API?**
If local Ollama is not running, `rag.py` uses an extractive QA fallback that scores sentences in the retrieved chunks by query-keyword overlap and semantic rank, returning the top matching sentences verbatim.

**11. How do you prevent hallucinations on out-of-scope questions?**
If no retrieved chunks pass `SIMILARITY_THRESHOLD` (1.35) or no sentences share meaningful keywords with the question, `answer()` returns `{"answer": "[not found]", "sources": []}`.

**12. What does the required `answer(question: str) -> dict` function return?**
It returns a dictionary with two keys: `"answer"` (a string, or `"[not found]"`) and `"sources"` (a sorted list of supporting 1-based page numbers, or `[]`).

**13. How did your system perform on the 5 assessment questions?**
All 5 mandatory questions (plus 1 paraphrased and 1 unrelated question) passed (`7/7` in `evaluate.py`): Q1, Q3, and Q4 returned grounded answers with pages `[11, 15]`, `[11, 27]`, and `[5, 39]`; Q2 and Q5 returned `"[not found]"`.

**14. How do you protect confidential data and secrets?**
No external APIs are called, `.env` stores configuration, and `.gitignore` excludes `*.pdf`, `.env`, `.venv/`, and `chroma_db/`.

**15. What is the main limitation of the current setup and how can it be improved?**
In extractive fallback mode, answers are verbatim sentences rather than paraphrased summaries. Installing Ollama with a local model (like `llama3.2`) enables full generative synthesis while staying 100% local.
