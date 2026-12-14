"""
PDF Ingestion Pipeline for NovaPay HR Policy Assistant.

Extracts text page-by-page from novapay_global_hr_manual_50p.pdf using PyMuPDF,
splits text into page-aware chunks (~700-1000 chars with 150-char overlap) while
preserving complete sentences and headings where possible, and stores embeddings
in a persistent ChromaDB collection using ChromaDB's default ONNX all-MiniLM-L6-v2.
"""

import hashlib
import json
import os
import re
from pathlib import Path
from typing import Dict, List, Tuple

import chromadb
from chromadb.utils import embedding_functions
import fitz  # PyMuPDF
from dotenv import load_dotenv

load_dotenv()

PROJECT_ROOT = Path(__file__).resolve().parent
DEFAULT_PDF_PATH = PROJECT_ROOT / os.getenv("PDF_PATH", "novapay_global_hr_manual_50p.pdf")
DEFAULT_DB_DIR = PROJECT_ROOT / os.getenv("CHROMA_DB_DIR", "chroma_db")
COLLECTION_NAME = os.getenv("CHROMA_COLLECTION_NAME", "novapay_hr_policy")


def compute_file_hash(file_path: Path) -> str:
    """Compute SHA-256 hash of a file to detect content changes."""
    sha256 = hashlib.sha256()
    with file_path.open("rb") as f:
        for block in iter(lambda: f.read(65536), b""):
            sha256.update(block)
    return sha256.hexdigest()


def extract_pages(pdf_path: Path) -> List[Tuple[int, str]]:
    """
    Extract text from every page of the PDF.
    Returns a list of (1_based_page_number, page_text) tuples.
    """
    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found at: {pdf_path}")

    pages: List[Tuple[int, str]] = []
    with fitz.open(pdf_path) as doc:
        for page_index in range(len(doc)):
            page = doc[page_index]
            text = page.get_text("text") or ""
            # Normalize excessive blank lines while keeping paragraph/heading breaks
            text = re.sub(r"\n{3,}", "\n\n", text).strip()
            pages.append((page_index + 1, text))
    return pages


def _split_into_sentences(text: str) -> List[str]:
    """
    Split text into sentence-like units, preserving paragraph/heading boundaries.
    """
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    units: List[str] = []
    for para in paragraphs:
        # Keep short headings intact; split longer paragraphs on sentence boundaries
        if len(para) <= 120 and "\n" not in para:
            units.append(para)
        else:
            sentences = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])", para)
            for s in sentences:
                s_clean = s.strip()
                if s_clean:
                    units.append(s_clean)
    return units


def chunk_page_text(
    page_num: int,
    text: str,
    target_min: int = 700,
    target_max: int = 1000,
    overlap: int = 150,
) -> List[Dict]:
    """
    Create page-aware chunks of ~700-1000 characters with ~150-char overlap.
    Preserves headings and complete sentences wherever possible.
    """
    if not text.strip():
        return []

    units = _split_into_sentences(text)
    chunks: List[Dict] = []
    current_units: List[str] = []
    current_len = 0

    for unit in units:
        unit_len = len(unit)
        # If a single unit exceeds target_max on its own, flush current and split it
        if unit_len > target_max:
            if current_units:
                chunks.append({
                    "page": page_num,
                    "text": "\n".join(current_units).strip(),
                })
                current_units = []
                current_len = 0

            start = 0
            while start < unit_len:
                end = min(start + target_max, unit_len)
                chunks.append({
                    "page": page_num,
                    "text": unit[start:end].strip(),
                })
                if end >= unit_len:
                    break
                start = max(0, end - overlap)
            continue

        # If adding this unit stays within target_max, append it
        if current_len + unit_len + (1 if current_units else 0) <= target_max:
            current_units.append(unit)
            current_len += unit_len + (1 if len(current_units) > 1 else 0)
        else:
            # Flush current chunk
            chunk_text = "\n".join(current_units).strip()
            if chunk_text:
                chunks.append({"page": page_num, "text": chunk_text})

            # Build overlap from the tail of current_units (~150 chars)
            overlap_units: List[str] = []
            overlap_len = 0
            for prev_unit in reversed(current_units):
                if overlap_len + len(prev_unit) <= overlap or not overlap_units:
                    overlap_units.insert(0, prev_unit)
                    overlap_len += len(prev_unit) + 1
                else:
                    break

            current_units = overlap_units + [unit]
            current_len = sum(len(u) for u in current_units) + max(0, len(current_units) - 1)

    if current_units:
        chunk_text = "\n".join(current_units).strip()
        if chunk_text:
            chunks.append({"page": page_num, "text": chunk_text})

    return chunks


def get_chroma_client_and_collection(db_dir: Path = DEFAULT_DB_DIR):
    """
    Initialize PersistentClient and return (client, collection, embedding_fn).
    Uses ChromaDB's default ONNX all-MiniLM-L6-v2 embedding model.
    """
    db_dir.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(path=str(db_dir))
    embedding_fn = embedding_functions.DefaultEmbeddingFunction()
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=embedding_fn,
        metadata={"hnsw:space": "l2"},
    )
    return client, collection, embedding_fn


def ingest_pdf(
    pdf_path: Path = DEFAULT_PDF_PATH,
    db_dir: Path = DEFAULT_DB_DIR,
    force_rebuild: bool = False,
) -> Dict:
    """
    Ingest the PDF into ChromaDB if not already indexed or if the PDF hash changed.
    Returns ingestion statistics.
    """
    pdf_hash = compute_file_hash(pdf_path)
    meta_file = db_dir / "index_meta.json"

    client, collection, _ = get_chroma_client_and_collection(db_dir)

    if not force_rebuild and meta_file.exists():
        try:
            saved_meta = json.loads(meta_file.read_text(encoding="utf-8"))
            if (
                saved_meta.get("pdf_hash") == pdf_hash
                and saved_meta.get("collection_name") == COLLECTION_NAME
                and collection.count() > 0
            ):
                return {
                    "status": "reused",
                    "pdf_path": str(pdf_path),
                    "pdf_hash": pdf_hash,
                    "pages_processed": saved_meta.get("pages_processed", 50),
                    "chunks_stored": collection.count(),
                    "collection_name": COLLECTION_NAME,
                }
        except (json.JSONDecodeError, OSError):
            pass

    # Rebuild collection cleanly when PDF changed or index is missing
    if collection.count() > 0:
        client.delete_collection(name=COLLECTION_NAME)
        _, collection, _ = get_chroma_client_and_collection(db_dir)

    pages = extract_pages(pdf_path)
    all_chunks: List[Dict] = []
    for page_num, page_text in pages:
        page_chunks = chunk_page_text(page_num, page_text)
        all_chunks.extend(page_chunks)

    ids: List[str] = []
    documents: List[str] = []
    metadatas: List[Dict] = []

    for idx, chunk in enumerate(all_chunks):
        chunk_id = f"p{chunk['page']:02d}_c{idx:04d}"
        ids.append(chunk_id)
        documents.append(chunk["text"])
        metadatas.append({
            "source": pdf_path.name,
            "page": int(chunk["page"]),
            "chunk_index": idx,
        })

    # Add in batches to ChromaDB (generates real ONNX embeddings)
    batch_size = 64
    for start in range(0, len(documents), batch_size):
        end = start + batch_size
        collection.add(
            ids=ids[start:end],
            documents=documents[start:end],
            metadatas=metadatas[start:end],
        )

    meta_payload = {
        "pdf_path": str(pdf_path.name),
        "pdf_hash": pdf_hash,
        "pages_processed": len(pages),
        "chunks_stored": len(documents),
        "collection_name": COLLECTION_NAME,
    }
    meta_file.write_text(json.dumps(meta_payload, indent=2), encoding="utf-8")

    return {
        "status": "rebuilt",
        "pdf_path": str(pdf_path),
        "pdf_hash": pdf_hash,
        "pages_processed": len(pages),
        "chunks_stored": len(documents),
        "collection_name": COLLECTION_NAME,
    }


if __name__ == "__main__":
    stats = ingest_pdf()
    print(json.dumps(stats, indent=2))
