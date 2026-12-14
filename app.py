"""
NovaPay AI — HR Policy Assistant (Pastel Glassmorphism UI).
Preserves the existing RAG backend (ingest.py, rag.py, presenter.py, chroma_db/).
"""

import json
import uuid
from pathlib import Path

import streamlit as st

from ingest import (
    COLLECTION_NAME,
    DEFAULT_DB_DIR,
    DEFAULT_PDF_PATH,
    get_chroma_client_and_collection,
    ingest_pdf,
)
from presenter import format_answer_for_display
from rag import _check_ollama_available, answer, retrieve_chunks

st.set_page_config(
    page_title="NovaPay AI · HR Policy Assistant",
    page_icon="N",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Session state: list of uniquely identified Q&A items
if "qa_items" not in st.session_state:
    st.session_state.qa_items = []
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None
if "show_copy_id" not in st.session_state:
    st.session_state.show_copy_id = None
if "show_kb_panel" not in st.session_state:
    st.session_state.show_kb_panel = False

st.markdown(
    """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: #242033;
            background:
                radial-gradient(at 12% 18%, #FCE7F3 0px, transparent 52%),
                radial-gradient(at 88% 12%, #E0F2FE 0px, transparent 50%),
                radial-gradient(at 82% 85%, #EDE9FE 0px, transparent 52%),
                radial-gradient(at 18% 85%, #FFF8E7 0px, transparent 50%),
                #FAF7FF;
            background-attachment: fixed;
        }

        .block-container {
            max-width: 820px;
            padding-top: 2.25rem;
            padding-bottom: 5.5rem;
        }

        h1 a, h2 a, h3 a { display: none !important; }

        /* Floating Glass Top Navigation Bar */
        .np-glass-nav {
            display: flex;
            align-items: center;
            justify-content: space-between;
            background: rgba(255, 255, 255, 0.65);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.85);
            border-radius: 16px;
            padding: 0.65rem 1.1rem;
            box-shadow: 0 4px 20px rgba(139, 92, 246, 0.08);
            margin-bottom: 1.25rem;
        }
        .np-nav-brand {
            display: flex;
            align-items: center;
            gap: 0.6rem;
            font-weight: 600;
            font-size: 15px;
            color: #242033;
        }
        .np-nav-status {
            display: inline-flex;
            align-items: center;
            gap: 6px;
            font-size: 12px;
            color: #746C80;
            font-weight: 500;
        }

        /* Welcome Screen & 3D Iridescent Orb */
        .np-welcome {
            text-align: center;
            padding: 1rem 1rem 0.5rem 1rem;
        }
        .np-brand-pill {
            display: inline-block;
            font-size: 12px;
            font-weight: 600;
            letter-spacing: 0.04em;
            color: #8B5CF6;
            background: rgba(255, 255, 255, 0.72);
            border: 1px solid rgba(139, 92, 246, 0.22);
            border-radius: 999px;
            padding: 0.25rem 0.85rem;
            margin-bottom: 0.75rem;
        }
        .np-welcome h1 {
            font-size: 32px;
            font-weight: 600;
            color: #242033;
            letter-spacing: -0.02em;
            margin: 0 0 0.35rem 0;
        }
        .np-welcome p {
            font-size: 15px;
            color: #746C80;
            margin: 0 auto 1.25rem auto;
        }

        .np-orb-wrap {
            display: flex;
            flex-direction: column;
            align-items: center;
            margin: 0.5rem 0 1.25rem 0;
        }
        .np-orb {
            width: 88px;
            height: 88px;
            border-radius: 50%;
            background:
                radial-gradient(circle at 30% 28%, rgba(255,255,255,0.95) 0%, rgba(255,255,255,0.2) 22%, transparent 45%),
                radial-gradient(circle at 72% 72%, #38BDF8 0%, transparent 55%),
                radial-gradient(circle at 25% 75%, #D966B5 0%, transparent 60%),
                linear-gradient(135deg, #F9A8D4 0%, #8B5CF6 52%, #67E8F9 100%);
            box-shadow:
                0 12px 32px rgba(139, 92, 246, 0.28),
                0 0 24px rgba(217, 102, 181, 0.22),
                inset 0 -6px 14px rgba(36, 32, 51, 0.14);
            animation: npFloat 5s ease-in-out infinite;
        }
        .np-orb-shadow {
            width: 64px;
            height: 10px;
            margin-top: 10px;
            border-radius: 50%;
            background: radial-gradient(ellipse at center, rgba(139, 92, 246, 0.22) 0%, transparent 72%);
            animation: npShadow 5s ease-in-out infinite;
        }
        @keyframes npFloat {
            0%, 100% { transform: translateY(0px) scale(1); }
            50% { transform: translateY(-6px) scale(1.03); }
        }
        @keyframes npShadow {
            0%, 100% { transform: scale(1); opacity: 0.85; }
            50% { transform: scale(0.88); opacity: 0.55; }
        }
        @media (prefers-reduced-motion: reduce) {
            .np-orb, .np-orb-shadow { animation: none !important; }
        }

        /* Glass Buttons & Sample Question Cards */
        div.stButton > button {
            background: rgba(255, 255, 255, 0.68);
            backdrop-filter: blur(10px);
            color: #242033;
            border: 1px solid rgba(255, 255, 255, 0.9);
            border-radius: 14px;
            padding: 0.7rem 0.95rem;
            font-size: 13.5px;
            font-weight: 500;
            text-align: left;
            white-space: normal !important;
            height: auto !important;
            line-height: 1.45 !important;
            box-shadow: 0 2px 10px rgba(36, 32, 51, 0.04);
            transition: all 0.2s ease;
        }
        div.stButton > button:hover {
            border-color: #D966B5;
            background: rgba(255, 255, 255, 0.9);
            color: #242033;
            box-shadow: 0 4px 16px rgba(217, 102, 181, 0.16);
        }

        /* User & Assistant Glass Cards */
        .np-user-bubble {
            background: linear-gradient(135deg, rgba(237, 233, 254, 0.85), rgba(252, 231, 243, 0.75));
            backdrop-filter: blur(10px);
            border: 1px solid rgba(255, 255, 255, 0.9);
            border-radius: 16px;
            padding: 0.85rem 1.1rem;
            color: #242033;
            font-weight: 500;
            margin-bottom: 0.5rem;
        }
        .np-assistant-card {
            background: rgba(255, 255, 255, 0.72);
            backdrop-filter: blur(14px);
            border: 1px solid rgba(255, 255, 255, 0.9);
            border-radius: 16px;
            padding: 1rem 1.2rem;
            color: #242033;
            box-shadow: 0 4px 20px rgba(36, 32, 51, 0.05);
            margin-bottom: 0.75rem;
        }
        .np-cite-pill {
            display: inline-block;
            font-size: 12px;
            font-weight: 600;
            color: #8B5CF6;
            background: rgba(237, 233, 254, 0.85);
            border: 1px solid rgba(139, 92, 246, 0.2);
            border-radius: 999px;
            padding: 2px 10px;
            margin-right: 6px;
            margin-top: 6px;
        }

        [data-testid="stChatInput"] {
            max-width: 820px;
            margin: 0 auto;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

# Load real Knowledge Base status
db_connected = False
pages_count = 0
chunks_count = 0
try:
    meta_file = Path(DEFAULT_DB_DIR) / "index_meta.json"
    if meta_file.exists():
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        pages_count = meta.get("pages_processed", 0)
    _, collection, _ = get_chroma_client_and_collection(DEFAULT_DB_DIR)
    chunks_count = collection.count()
    if chunks_count == 0:
        stats = ingest_pdf()
        chunks_count = stats["chunks_stored"]
        pages_count = stats["pages_processed"]
    db_connected = True
except Exception:
    db_connected = False

ollama_model = _check_ollama_available()
answer_mode = f"Ollama ({ollama_model})" if ollama_model else "Extractive QA Fallback"

# Exact 5 Original Assignment Questions
SAMPLE_QUESTIONS = [
    "What is the cliff period and total vesting schedule for Employee Stock Ownership Plans (ESOPs) granted to Band-3 engineers?",
    "Which items are listed on the 4th-floor cafeteria lunch menu for this Friday?",
    "What is the maximum daily hotel-lodging reimbursement limit, in USD, for employee business travel to Tier-1 international cities?",
    "How many weeks of paid paternity leave are full-time employees entitled to, and within what period after the child's birth must the leave be taken?",
    "What annual percentage rate (APR) is charged on NovaPay's consumer gold credit card?",
]

# Top Floating Glass Navigation Bar
dot_color = "#16A34A" if db_connected else "#DC2626"
conn_label = "Knowledge Base Connected" if db_connected else "Disconnected"
st.markdown(
    f"""
    <div class="np-glass-nav">
        <div class="np-nav-brand">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <defs>
                    <linearGradient id="npGrad" x1="0" y1="0" x2="24" y2="24">
                        <stop offset="0%" stop-color="#D966B5"/>
                        <stop offset="100%" stop-color="#8B5CF6"/>
                    </linearGradient>
                </defs>
                <rect width="24" height="24" rx="7" fill="url(#npGrad)"/>
                <path d="M7.5 16.5V7.5L16.5 16.5V7.5" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span>NovaPay AI</span>
        </div>
        <div class="np-nav-status">
            <span style="width:8px;height:8px;border-radius:50%;background:{dot_color};display:inline-block;"></span>
            <span>{conn_label}</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# Compact Action Controls
ctrl1, ctrl2, ctrl3 = st.columns([1, 1, 2])
with ctrl1:
    if st.button("New Chat", use_container_width=True):
        st.session_state.qa_items = []
        st.session_state.pending_question = None
        st.session_state.show_copy_id = None
        st.rerun()
with ctrl2:
    if st.button("Knowledge Base", use_container_width=True):
        st.session_state.show_kb_panel = not st.session_state.show_kb_panel

if st.session_state.show_kb_panel:
    with st.expander("Knowledge Base & Technical Details", expanded=True):
        st.markdown(f"- **Document:** `{DEFAULT_PDF_PATH.name}`")
        st.markdown(f"- **PDF Pages:** `{pages_count}` | **Indexed Chunks:** `{chunks_count}`")
        st.markdown(f"- **Collection:** `{COLLECTION_NAME}`")
        st.markdown("- **Embedding Model:** `ONNX all-MiniLM-L6-v2`")
        st.markdown(f"- **Answer Mode:** `{answer_mode}`")
        st.markdown(f"- **Status:** `{conn_label}`")

# Welcome Screen (only when no Q&A items exist)
if not st.session_state.qa_items:
    st.markdown(
        """
        <div class="np-welcome">
            <div class="np-brand-pill">NovaPay AI</div>
            <h1>Your HR questions, answered.</h1>
            <p>Intelligent, accurate and source-backed HR assistance.</p>
            <div class="np-orb-wrap">
                <div class="np-orb"></div>
                <div class="np-orb-shadow"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("##### Try a sample question")
    for idx, sq in enumerate(SAMPLE_QUESTIONS, start=1):
        if st.button(f"Q{idx}. {sq}", key=f"welcome_q_{idx}", use_container_width=True):
            st.session_state.pending_question = sq
            st.rerun()
else:
    with st.expander("Try a sample question", expanded=False):
        for idx, sq in enumerate(SAMPLE_QUESTIONS, start=1):
            if st.button(f"Q{idx}. {sq}", key=f"active_q_{idx}", use_container_width=True):
                st.session_state.pending_question = sq
                st.rerun()

# Render Active Q&A Items with Individual Clear Buttons
for item in st.session_state.qa_items:
    item_id = item["id"]
    q_col, clr_col = st.columns([9, 1])
    with q_col:
        st.markdown(
            f'<div class="np-user-bubble">{item["question"]}</div>',
            unsafe_allow_html=True,
        )
    with clr_col:
        if st.button("✕", key=f"clear_{item_id}", help="Clear this question and answer"):
            st.session_state.qa_items = [
                x for x in st.session_state.qa_items if x["id"] != item_id
            ]
            if st.session_state.show_copy_id == item_id:
                st.session_state.show_copy_id = None
            st.rerun()

    st.markdown('<div class="np-assistant-card">', unsafe_allow_html=True)
    st.markdown(item["markdown"])
    if item["sources"]:
        pills = "".join(f'<span class="np-cite-pill">Page {p}</span>' for p in item["sources"])
        st.markdown(pills, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1, 5])
    with c1:
        if st.button("Copy", key=f"copy_{item_id}"):
            st.session_state.show_copy_id = (
                None if st.session_state.show_copy_id == item_id else item_id
            )
    if st.session_state.show_copy_id == item_id:
        st.code(item["plain_text"], language=None)

    if item["passages"]:
        with st.expander("Source Evidence (Retrieved PDF Passages)"):
            for i, p in enumerate(item["passages"], start=1):
                st.markdown(f"**Page {p['page']}** (distance `{p['distance']:.4f}`)")
                st.text(p["text"])
                st.divider()

# Chat Input Composer
user_input = st.chat_input("Ask me anything about NovaPay HR policies...")
active_question = user_input or st.session_state.pending_question
if st.session_state.pending_question:
    st.session_state.pending_question = None

if active_question:
    with st.spinner("Searching NovaPay HR policies..."):
        try:
            raw_res = answer(active_question)
            passages = retrieve_chunks(active_question)
            presented = format_answer_for_display(
                raw_res["answer"],
                raw_res.get("sources", []),
                question=active_question,
            )
            st.session_state.qa_items.append({
                "id": uuid.uuid4().hex[:8],
                "question": active_question,
                "markdown": presented["markdown"],
                "plain_text": presented["plain_text"],
                "sources": presented["sources"],
                "passages": passages,
            })
            st.rerun()
        except Exception as exc:
            st.error(f"Unable to process your request: {exc}")
