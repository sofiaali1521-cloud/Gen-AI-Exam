"""
Evaluation script for NovaPay HR RAG Assistant.
Imports and calls answer(question) from rag.py, records retrieved chunk IDs,
page numbers, and similarity distances for debugging, compares actual vs.
expected results, and saves results.json and results.md.
"""

import json
from pathlib import Path

from ingest import DEFAULT_DB_DIR, get_chroma_client_and_collection, ingest_pdf
from rag import TOP_K, answer

PROJECT_ROOT = Path(__file__).resolve().parent
QUESTIONS_FILE = PROJECT_ROOT / "questions.json"
RESULTS_JSON = PROJECT_ROOT / "results.json"
RESULTS_MD = PROJECT_ROOT / "results.md"


def debug_retrieve(question: str, top_k: int = TOP_K) -> list:
    """Query ChromaDB directly to log chunk IDs, pages, and L2 distances."""
    _, collection, _ = get_chroma_client_and_collection(DEFAULT_DB_DIR)
    res = collection.query(
        query_texts=[question],
        n_results=top_k,
        include=["metadatas", "distances"],
    )
    ids = res.get("ids", [[]])[0]
    metas = res.get("metadatas", [[]])[0]
    dists = res.get("distances", [[]])[0]
    return [
        {
            "chunk_id": cid,
            "page": int(meta.get("page", 0)),
            "distance": round(float(dist), 4),
        }
        for cid, meta, dist in zip(ids, metas, dists)
    ]


def main() -> None:
    ingest_stats = ingest_pdf()
    print(f"DB Status: {ingest_stats['status']} | Chunks: {ingest_stats['chunks_stored']}\n")

    questions = json.loads(QUESTIONS_FILE.read_text(encoding="utf-8"))
    records = []
    passed = 0

    for item in questions:
        qid = item["id"]
        q = item["question"]
        expect_found = item["expect_found"]
        expected_pages = item["expected_pages"]
        expected_answer = item["expected_answer"]

        actual = answer(q)
        debug_chunks = debug_retrieve(q)

        is_found = actual["answer"] != "[not found]" and len(actual["sources"]) > 0
        if expect_found:
            page_ok = any(p in actual["sources"] for p in expected_pages)
            ok = is_found and page_ok
        else:
            ok = actual["answer"] == "[not found]" and actual["sources"] == []

        if ok:
            passed += 1

        status = "PASS" if ok else "FAIL"
        print(f"=== {qid} [{status}] ===")
        print(f"Question       : {q}")
        print(f"Expected       : {expected_answer} (pages: {expected_pages})")
        print(f"Actual Answer  : {actual['answer']}")
        print(f"Actual Sources : {actual['sources']}")
        print(f"Debug Chunks   : {debug_chunks}\n")

        records.append({
            "id": qid,
            "question": q,
            "status": status,
            "expect_found": expect_found,
            "expected_pages": expected_pages,
            "expected_answer": expected_answer,
            "actual_answer": actual["answer"],
            "actual_sources": actual["sources"],
            "debug_chunks": debug_chunks,
        })

    print(f"Summary: {passed}/{len(questions)} checks passed.")

    RESULTS_JSON.write_text(
        json.dumps({"db_status": ingest_stats, "summary": f"{passed}/{len(questions)}", "results": records}, indent=2),
        encoding="utf-8",
    )

    md_lines = [
        "# NovaPay HR RAG — Evaluation Results",
        "",
        f"- **DB Status:** `{ingest_stats['status']}` (`{ingest_stats['chunks_stored']}` chunks)",
        f"- **Summary:** `{passed}/{len(questions)}` checks passed",
        "",
    ]
    for r in records:
        md_lines.extend([
            f"## {r['id']} — {r['status']}",
            f"**Question:** {r['question']}",
            f"- **Expected:** {r['expected_answer']} (Pages: `{r['expected_pages']}`)",
            f"- **Actual Answer:** {r['actual_answer']}",
            f"- **Actual Sources:** `{r['actual_sources']}`",
            f"- **Retrieved Chunks (debug):** `{r['debug_chunks']}`",
            "",
        ])
    RESULTS_MD.write_text("\n".join(md_lines), encoding="utf-8")


if __name__ == "__main__":
    main()
