import streamlit as st
import time
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

from config.config import Config
from vector_db.vector_store import VectorStore
from rag_pipeline import RAGPipeline
from document_processor import DocumentProcessor
from groq_models import get_available_models, get_recommended_models

st.set_page_config(
    page_title="AI Tutor for Grade Wise Exam Preparation",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');
@import url('https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@latest/tabler-icons.min.css');

/* ── Base ─────────────────────────────────────────────── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0d0f1a;
    color: #e2e8f0;
}

#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ──────────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: #0a0c16 !important;
    border-right: 1px solid rgba(139,92,246,0.15) !important;
}

[data-testid="stSidebar"] * {
    color: #cbd5e1 !important;
}

/* ── Buttons (Streamlit native) ───────────────────────── */
.stButton > button {
    background: transparent !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    color: #94a3b8 !important;
    border-radius: 10px !important;
    font-size: 13px !important;
    font-weight: 500 !important;
    transition: all 0.2s ease !important;
    text-align: left !important;
    padding: 0.5rem 1rem !important;
}

.stButton > button:hover {
    background: rgba(139,92,246,0.1) !important;
    border-color: rgba(139,92,246,0.35) !important;
    color: #a78bfa !important;
    transform: translateX(2px) !important;
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #7c3aed, #4f46e5) !important;
    border-color: transparent !important;
    color: #ffffff !important;
    box-shadow: 0 4px 14px rgba(124,58,237,0.35) !important;
}

.stButton > button[kind="primary"]:hover {
    transform: translateY(-1px) translateX(0px) !important;
    box-shadow: 0 6px 20px rgba(124,58,237,0.5) !important;
}

/* ── Sliders ──────────────────────────────────────────── */
.stSlider > div > div > div > div {
    background: linear-gradient(90deg, #7c3aed, #4f46e5) !important;
}

/* ── Selectbox ────────────────────────────────────────── */
div[data-baseweb="select"] > div {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 10px !important;
    color: #e2e8f0 !important;
}

div[data-baseweb="select"] > div:hover {
    border-color: rgba(139,92,246,0.4) !important;
}

/* ── Text Input ───────────────────────────────────────── */
.stTextInput input {
    background: rgba(255,255,255,0.04) !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    border-radius: 12px !important;
    color: #e2e8f0 !important;
    padding: 0.65rem 1rem !important;
    font-size: 14px !important;
    transition: all 0.2s ease !important;
}

.stTextInput input:focus {
    border-color: #7c3aed !important;
    box-shadow: 0 0 0 3px rgba(124,58,237,0.18) !important;
}

.stTextInput input::placeholder {
    color: #475569 !important;
}

/* ── Alerts / Info ────────────────────────────────────── */
.stAlert {
    background: rgba(124,58,237,0.08) !important;
    border: 1px solid rgba(124,58,237,0.2) !important;
    border-radius: 12px !important;
    color: #c4b5fd !important;
}

/* ── Metrics ──────────────────────────────────────────── */
[data-testid="stMetricValue"] {
    color: #a78bfa !important;
    font-weight: 700 !important;
    font-size: 2rem !important;
}

[data-testid="stMetricLabel"] {
    color: #64748b !important;
}

/* ── Progress bar ─────────────────────────────────────── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #7c3aed, #4f46e5) !important;
}

hr { border-color: rgba(255,255,255,0.06) !important; }

/* ═══════════════════════════════════════════════════════
   CUSTOM COMPONENTS
═══════════════════════════════════════════════════════ */

/* ── Sidebar Brand ────────────────────────────────────── */
.brand-block {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 4px 0 18px;
    border-bottom: 1px solid rgba(139,92,246,0.15);
    margin-bottom: 10px;
}

.brand-icon {
    width: 38px;
    height: 38px;
    background: linear-gradient(135deg, #7c3aed, #4f46e5);
    border-radius: 10px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    flex-shrink: 0;
    box-shadow: 0 4px 12px rgba(124,58,237,0.4);
}

.brand-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 15px;
    font-weight: 700;
    color: #f1f5f9;
    line-height: 1.2;
}

.brand-sub {
    font-size: 10px;
    color: #64748b;
    font-weight: 400;
}

/* ── Nav Section Label ────────────────────────────────── */
.nav-label {
    font-size: 9px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: #475569;
    font-weight: 600;
    padding: 10px 0 4px;
}

/* ── Status Pills ─────────────────────────────────────── */
.status-block {
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid rgba(255,255,255,0.06);
}

.status-row {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 5px 8px;
    border-radius: 8px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 5px;
    font-size: 11px;
    color: #64748b;
}

.dot {
    width: 6px;
    height: 6px;
    border-radius: 50%;
    flex-shrink: 0;
}

.dot-green { background: #22c55e; box-shadow: 0 0 6px #22c55e; }
.dot-amber { background: #f59e0b; box-shadow: 0 0 6px #f59e0b; }
.dot-red   { background: #ef4444; box-shadow: 0 0 6px #ef4444; }

.model-chip {
    display: flex;
    align-items: center;
    gap: 6px;
    padding: 5px 8px;
    border-radius: 8px;
    background: rgba(124,58,237,0.12);
    border: 1px solid rgba(124,58,237,0.25);
    font-size: 11px;
    color: #a78bfa;
    margin-bottom: 5px;
}

/* ── Credit Block ─────────────────────────────────────── */
.credit-block {
    margin-top: 12px;
    padding: 12px;
    border-radius: 12px;
    background: linear-gradient(135deg, rgba(124,58,237,0.12), rgba(79,70,229,0.08));
    border: 1px solid rgba(124,58,237,0.2);
    text-align: center;
}

.credit-name {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 13px;
    font-weight: 700;
    background: linear-gradient(135deg, #a78bfa, #818cf8);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    display: block;
    margin-bottom: 2px;
}

.credit-label {
    font-size: 10px;
    color: #64748b;
    display: block;
    margin-bottom: 6px;
}

.credit-badge {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 8px;
    border-radius: 20px;
    background: rgba(124,58,237,0.15);
    border: 1px solid rgba(124,58,237,0.3);
    font-size: 10px;
    color: #a78bfa;
    font-weight: 500;
}

/* ── Page Header ──────────────────────────────────────── */
.page-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 0 20px;
    border-bottom: 1px solid rgba(255,255,255,0.06);
    margin-bottom: 24px;
}

.page-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 22px;
    font-weight: 700;
    color: #f1f5f9;
}

.page-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    background: rgba(34,197,94,0.12);
    border: 1px solid rgba(34,197,94,0.25);
    color: #86efac;
}

/* ── Subject Filter Tabs ──────────────────────────────── */
.subject-tabs {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 20px;
}

.subject-tab {
    padding: 5px 14px;
    border-radius: 20px;
    font-size: 12px;
    font-weight: 500;
    border: 1px solid rgba(255,255,255,0.08);
    background: rgba(255,255,255,0.03);
    color: #64748b;
    cursor: default;
    white-space: nowrap;
}

.subject-tab.active {
    background: rgba(124,58,237,0.18);
    border-color: rgba(124,58,237,0.4);
    color: #a78bfa;
}

/* ── Greeting / Empty State ───────────────────────────── */
.greeting-wrap {
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-height: 52vh;
    text-align: center;
    padding: 32px 16px;
}

.greeting-avatar {
    width: 72px;
    height: 72px;
    border-radius: 50%;
    background: linear-gradient(135deg, #7c3aed22, #4f46e522);
    border: 1px solid rgba(124,58,237,0.3);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
    margin-bottom: 16px;
    box-shadow: 0 0 32px rgba(124,58,237,0.2);
}

.greeting-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 28px;
    font-weight: 700;
    background: linear-gradient(135deg, #a78bfa, #818cf8, #60a5fa);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 8px;
}

.greeting-sub {
    font-size: 14px;
    color: #64748b;
    max-width: 400px;
    line-height: 1.6;
    margin-bottom: 28px;
}

/* ── Suggestion Cards ─────────────────────────────────── */
.suggestion-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 10px;
    width: 100%;
    max-width: 480px;
}

.suggestion-card {
    padding: 14px;
    border: 1px solid rgba(255,255,255,0.06);
    border-radius: 14px;
    background: rgba(255,255,255,0.02);
    text-align: left;
    transition: all 0.2s ease;
    cursor: default;
}

.suggestion-card:hover {
    background: rgba(124,58,237,0.08);
    border-color: rgba(124,58,237,0.25);
    transform: translateY(-1px);
}

.sug-icon {
    font-size: 20px;
    margin-bottom: 6px;
    display: block;
    color: #7c3aed;
}

.sug-text {
    font-size: 12px;
    color: #94a3b8;
    line-height: 1.4;
}

/* ── RAG Pipeline Bar ─────────────────────────────────── */
.rag-bar {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 14px;
    border-radius: 10px;
    background: rgba(124,58,237,0.06);
    border: 1px solid rgba(124,58,237,0.15);
    margin: 8px 0;
    font-size: 11px;
    color: #64748b;
    flex-wrap: wrap;
}

.rag-step {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 9px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 500;
    border: 1px solid rgba(255,255,255,0.08);
    background: rgba(255,255,255,0.03);
    color: #475569;
}

.rag-step.active {
    background: rgba(124,58,237,0.18);
    border-color: rgba(124,58,237,0.4);
    color: #a78bfa;
    animation: ragPulse 1.2s ease-in-out infinite;
}

.rag-step.done {
    background: rgba(34,197,94,0.1);
    border-color: rgba(34,197,94,0.25);
    color: #86efac;
}

.rag-arrow { color: #1e293b; font-size: 12px; }

@keyframes ragPulse {
    0%, 100% { opacity: 0.6; }
    50% { opacity: 1; }
}

/* ── Chat Messages ────────────────────────────────────── */
.chat-msg {
    padding: 14px 18px;
    border-radius: 16px;
    margin-bottom: 12px;
    animation: msgIn 0.3s cubic-bezier(0.16,1,0.3,1);
    line-height: 1.65;
    font-size: 14px;
}

@keyframes msgIn {
    from { opacity: 0; transform: translateY(10px); }
    to   { opacity: 1; transform: translateY(0); }
}

.chat-msg-user {
    background: linear-gradient(135deg, #7c3aed 0%, #4f46e5 100%);
    color: #f5f3ff;
    margin-left: 12%;
    border-bottom-right-radius: 5px;
    box-shadow: 0 4px 16px rgba(124,58,237,0.25);
}

.chat-msg-ai {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.07);
    color: #e2e8f0;
    margin-right: 12%;
    border-bottom-left-radius: 5px;
}

.msg-role {
    font-size: 10px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 6px;
    opacity: 0.55;
}

/* ── Source Citation ──────────────────────────────────── */
.source-cite {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    margin: 6px 4px 0 0;
    padding: 3px 9px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 500;
    background: rgba(124,58,237,0.12);
    border: 1px solid rgba(124,58,237,0.25);
    color: #a78bfa;
}

.source-block {
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px solid rgba(255,255,255,0.07);
}

.source-title {
    font-size: 10px;
    color: #475569;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    font-weight: 600;
    margin-bottom: 5px;
}

/* ── Model Selector Row ───────────────────────────────── */
.model-label {
    font-size: 11px;
    color: #475569;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin-bottom: 4px;
}

/* ── Input Toolbar ────────────────────────────────────── */
.input-toolbar {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-top: 8px;
    flex-wrap: wrap;
}

.toolbar-pill {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 3px 9px;
    border-radius: 20px;
    font-size: 11px;
    background: rgba(255,255,255,0.03);
    border: 1px solid rgba(255,255,255,0.07);
    color: #475569;
}

.toolbar-pill.active {
    background: rgba(124,58,237,0.1);
    border-color: rgba(124,58,237,0.25);
    color: #a78bfa;
}

.toolbar-hint {
    margin-left: auto;
    font-size: 10px;
    color: #334155;
}

/* ── Doc Progress ─────────────────────────────────────── */
.doc-row {
    padding: 12px 0;
    border-bottom: 1px solid rgba(255,255,255,0.05);
}

.doc-name {
    font-size: 13px;
    font-weight: 500;
    color: #e2e8f0;
    margin-bottom: 4px;
}

.doc-meta {
    font-size: 11px;
    color: #64748b;
}

/* ── About Feature Cards ──────────────────────────────── */
.feature-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
    gap: 12px;
    margin: 20px 0;
}

.feature-card {
    padding: 16px;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.06);
    background: rgba(255,255,255,0.02);
}

.feature-icon {
    font-size: 24px;
    margin-bottom: 8px;
    display: block;
}

.feature-title {
    font-size: 13px;
    font-weight: 600;
    color: #e2e8f0;
    margin-bottom: 4px;
}

.feature-desc {
    font-size: 12px;
    color: #64748b;
    line-height: 1.5;
}

/* ── Stack Card (Tech) ────────────────────────────────── */
.stack-item {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 10px 14px;
    border-radius: 10px;
    border: 1px solid rgba(255,255,255,0.05);
    background: rgba(255,255,255,0.02);
    margin-bottom: 6px;
    font-size: 13px;
}

.stack-role { color: #64748b; font-size: 11px; }
.stack-tech { color: #a78bfa; font-weight: 500; }

/* ── Course Block ─────────────────────────────────────── */
.course-block {
    padding: 16px;
    border-radius: 14px;
    border: 1px solid rgba(124,58,237,0.2);
    background: rgba(124,58,237,0.06);
    margin-top: 16px;
}

.course-label {
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #7c3aed;
    font-weight: 600;
    margin-bottom: 6px;
}

.course-value {
    font-size: 13px;
    color: #c4b5fd;
    margin-bottom: 2px;
}

/* ── Settings Card ────────────────────────────────────── */
.settings-card {
    padding: 16px;
    border-radius: 14px;
    border: 1px solid rgba(255,255,255,0.06);
    background: rgba(255,255,255,0.02);
    margin-bottom: 12px;
}

.settings-card-title {
    font-size: 12px;
    font-weight: 600;
    color: #94a3b8;
    text-transform: uppercase;
    letter-spacing: 0.07em;
    margin-bottom: 10px;
}

.api-row {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 6px 0;
    font-size: 13px;
    border-bottom: 1px solid rgba(255,255,255,0.04);
    color: #94a3b8;
}

.api-badge-ok {
    padding: 2px 8px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 600;
    background: rgba(34,197,94,0.12);
    border: 1px solid rgba(34,197,94,0.25);
    color: #86efac;
}

.api-badge-err {
    padding: 2px 8px;
    border-radius: 20px;
    font-size: 10px;
    font-weight: 600;
    background: rgba(239,68,68,0.12);
    border: 1px solid rgba(239,68,68,0.25);
    color: #fca5a5;
}

/* ── Version Badge ────────────────────────────────────── */
.version-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 600;
    background: rgba(124,58,237,0.1);
    border: 1px solid rgba(124,58,237,0.25);
    color: #a78bfa;
    margin-top: 8px;
/* ── Clickable Ribbons (Subject Pills) ────────────────── */
div[class*="st-key-subj_"] {
    display: inline-block !important;
    width: auto !important;
}

div[class*="st-key-subj_"] button {
    padding: 5px 14px !important;
    border-radius: 20px !important;
    font-size: 12px !important;
    font-weight: 500 !important;
    border: 1px solid rgba(255,255,255,0.08) !important;
    background: rgba(255,255,255,0.03) !important;
    color: #64748b !important;
    cursor: pointer !important;
    white-space: nowrap !important;
    text-align: center !important;
    justify-content: center !important;
    align-items: center !important;
    display: inline-flex !important;
    height: auto !important;
    min-height: unset !important;
    width: auto !important;
    transition: all 0.2s ease !important;
}

div[class*="st-key-subj_"] button:hover {
    background: rgba(124,58,237,0.1) !important;
    border-color: rgba(124,58,237,0.3) !important;
    color: #a78bfa !important;
}

/* ── Clickable Suggestion Cards ───────────────────────── */
div[class*="st-key-sug_btn_"] button {
    padding: 14px !important;
    border: 1px solid rgba(255,255,255,0.06) !important;
    border-radius: 14px !important;
    background: rgba(255,255,255,0.02) !important;
    text-align: left !important;
    align-items: flex-start !important;
    justify-content: flex-start !important;
    display: flex !important;
    flex-direction: column !important;
    width: 100% !important;
    min-height: 100px !important;
    height: auto !important;
    cursor: pointer !important;
    transition: all 0.2s ease !important;
}

div[class*="st-key-sug_btn_"] button:hover {
    background: rgba(124,58,237,0.08) !important;
    border-color: rgba(124,58,237,0.25) !important;
    transform: translateY(-1px) !important;
}

div[class*="st-key-sug_btn_"] button p {
    white-space: pre-line !important;
    text-align: left !important;
    width: 100% !important;
    margin: 0 !important;
    line-height: 1.4 !important;
    font-size: 12px !important;
    color: #94a3b8 !important;
}

/* Make first line (the emoji) look like the sug-icon */
div[class*="st-key-sug_btn_"] button p::first-line {
    font-size: 20px !important;
    line-height: 2 !important;
    font-weight: normal !important;
}
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Session state
# ──────────────────────────────────────────────

def initialize_session_state():
    defaults = {
        "messages": [],
        "rag_pipeline": None,
        "vector_store": None,
        "documents_loaded": False,
        "current_page": "chat",
        "model_settings": {
            "temperature": Config.TEMPERATURE,
            "top_k": Config.TOP_K_CHUNKS,
            "model_name": Config.LLM_MODEL,
        },
        "active_subject": "All Topics",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def load_rag_system():
    try:
        if st.session_state.vector_store is None:
            st.session_state.vector_store = VectorStore()
            if st.session_state.vector_store.load_from_disk():
                st.session_state.documents_loaded = True
        if st.session_state.rag_pipeline is None:
            st.session_state.rag_pipeline = RAGPipeline(st.session_state.vector_store)
        return True
    except Exception as e:
        st.error(f"Error initialising RAG system: {str(e)}")
        return False


# ──────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────

def render_sidebar():
    with st.sidebar:

        # Brand
        st.markdown("""
        <div class="brand-block">
            <div class="brand-icon">🎓</div>
            <div>
                <div class="brand-name">AI Tutor</div>
                <div class="brand-sub">Grade 1 to 12 · All Subjects</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Navigation
        st.markdown('<div class="nav-label">Study</div>', unsafe_allow_html=True)

        pages = [
            ("💬", "Chat with Tutor", "chat"),
            ("🃏", "Flashcards",      "flashcards"),
            ("✏️", "Practice Quiz",   "quiz"),
            ("📈", "My Progress",     "progress"),
        ]
        for icon, label, key in pages:
            kind = "primary" if st.session_state.current_page == key else "secondary"
            if st.button(f"{icon}  {label}", use_container_width=True, type=kind, key=f"nav_{key}"):
                st.session_state.current_page = key
                st.rerun()

        st.markdown('<div class="nav-label">Manage</div>', unsafe_allow_html=True)

        manage_pages = [
            ("📚", "Textbooks",  "documents"),
            ("⚙️", "Settings",   "settings"),
            ("ℹ️", "About",      "about"),
        ]
        for icon, label, key in manage_pages:
            kind = "primary" if st.session_state.current_page == key else "secondary"
            if st.button(f"{icon}  {label}", use_container_width=True, type=kind, key=f"nav_{key}"):
                st.session_state.current_page = key
                st.rerun()

        st.markdown("---")

        # Model controls
        st.markdown('<div class="nav-label">Model Controls</div>', unsafe_allow_html=True)

        temp = st.slider("🌡️ Temperature", 0.0, 2.0,
                         st.session_state.model_settings["temperature"],
                         step=0.1, key="sb_temp")
        st.session_state.model_settings["temperature"] = temp

        top_k = st.slider("📚 Retrieval Sources", 1, 10,
                           st.session_state.model_settings["top_k"],
                           key="sb_topk")
        st.session_state.model_settings["top_k"] = top_k

        st.markdown("---")

        if st.button("🔄  New Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()

        # System status
        st.markdown("""<div class="status-block">""", unsafe_allow_html=True)

        api_ok = bool(Config.API_KEY and Config.API_BASE_URL)
        dot_cls = "dot-green" if api_ok else "dot-red"
        api_label = "API ready" if api_ok else "API not configured"
        st.markdown(f"""
        <div class="status-row">
            <span class="dot {dot_cls}"></span>{api_label}
        </div>""", unsafe_allow_html=True)

        if st.session_state.documents_loaded:
            stats = st.session_state.vector_store.get_stats()
            dc = len(stats.get("documents", {}))
            cc = stats.get("total_chunks", 0)
            st.markdown(f"""
            <div class="status-row">
                <span class="dot dot-green"></span>{dc} books · {cc} chunks
            </div>""", unsafe_allow_html=True)
        else:
            st.markdown("""
            <div class="status-row">
                <span class="dot dot-amber"></span>No documents loaded
            </div>""", unsafe_allow_html=True)

        model_short = st.session_state.model_settings["model_name"].split("-")[0].upper()
        st.markdown(f"""
        <div class="model-chip">🤖 {st.session_state.model_settings["model_name"]}</div>
        """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # ── Developer Credit ──
        st.markdown("---")
        st.markdown("""
        <div class="credit-block">
            <span class="credit-name">✨ Fawad Ahmad</span>
            <span class="credit-label">Developer & AI Engineer</span>
            <span class="credit-badge">🎓 NUST SMME</span>
        </div>
        """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Chat page
# ──────────────────────────────────────────────

SUBJECTS = ["All Topics", "Living Things", "Matter & Energy", "Earth & Space", "Human Body"]

SUGGESTIONS = [
    ("🌿", "What is photosynthesis?"),
    ("💧", "Three states of matter"),
    ("❤️", "How does the heart work?"),
    ("🪐", "Tell me about the planets"),
]


def render_greeting():
    hour = datetime.now().hour
    greeting = "Good morning" if hour < 12 else ("Good afternoon" if hour < 18 else "Good evening")

    st.markdown(f"""
    <div class="greeting-wrap">
        <div class="greeting-avatar">🤖</div>
        <div class="greeting-title">{greeting}!</div>
        <div class="greeting-sub">
            I'm your personal AI Tutor. Ask me anything from your 1 to 12 textbooks
            — I'll find the exact answer with page references.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Suggestion cards
    col1, col2 = st.columns(2)
    for i, (icon, text) in enumerate(SUGGESTIONS):
        col = col1 if i % 2 == 0 else col2
        with col:
            if st.button(f"{icon}\n\n{text}", key=f"sug_btn_{i}", use_container_width=True):
                process_user_query(text)
                st.rerun()


def render_message(role, content, sources=None):
    cls = "chat-msg-user" if role == "user" else "chat-msg-ai"
    role_label = "You" if role == "user" else "AI Tutor"

    sources_html = ""
    if sources and role == "assistant":
        sources_html = '<div class="source-block"><div class="source-title">📖 Sources</div>'
        for s in sources:
            sources_html += f'<span class="source-cite">📄 {s["document"]} · Page {s["page"]}</span>'
        sources_html += "</div>"

    st.markdown(f"""
    <div class="chat-msg {cls}">
        <div class="msg-role">{role_label}</div>
        <div>{content}</div>
        {sources_html}
    </div>
    """, unsafe_allow_html=True)


def render_rag_steps(active_step: int):
    """active_step: 1=Retrieve  2=Rank  3=Generate  4=Done(all done)"""
    steps = [
        ("🔍", "Retrieve"),
        ("📊", "Rank"),
        ("✨", "Generate"),
        ("✅", "Done"),
    ]
    html = '<div class="rag-bar">⚡ RAG Pipeline&nbsp;&nbsp;'
    for i, (icon, label) in enumerate(steps, 1):
        if active_step > i:
            cls = "done"
        elif active_step == i:
            cls = "active"
        else:
            cls = ""
        html += f'<span class="rag-step {cls}">{icon} {label}</span>'
        if i < len(steps):
            html += '<span class="rag-arrow">›</span>'
    html += "</div>"
    return html


def on_model_change():
    st.session_state.model_settings["model_name"] = st.session_state.model_selector_key


def on_send():
    q = st.session_state.user_input
    if q and q.strip():
        process_user_query(q)
        st.session_state.user_input = ""


def render_chat_page():
    # Render columns for subject selection
    cols = st.columns(len(SUBJECTS))
    for i, s in enumerate(SUBJECTS):
        key_name = f"subj_{s.lower().replace(' & ', '_').replace(' ', '_')}"
        if cols[i].button(s, key=key_name, use_container_width=True):
            st.session_state.active_subject = s
            if s != "All Topics":
                process_user_query(f"Provide a quick detail response on the topic: {s}.")
            st.rerun()

    # Dynamic CSS to highlight the active tab
    active_key = f"subj_{st.session_state.active_subject.lower().replace(' & ', '_').replace(' ', '_')}"
    st.markdown(f"""
    <style>
    div.st-key-{active_key} button {{
        background: rgba(124,58,237,0.18) !important;
        border-color: rgba(124,58,237,0.4) !important;
        color: #a78bfa !important;
    }}
    </style>
    """, unsafe_allow_html=True)

    # Messages or greeting
    if not st.session_state.messages:
        render_greeting()
    else:
        for msg in st.session_state.messages:
            render_message(msg["role"], msg["content"], msg.get("sources"))

    st.markdown("<br>", unsafe_allow_html=True)

    # Model selector
    try:
        available_models = get_available_models(include_preview=False)
    except Exception:
        available_models = [
            "llama-3.3-70b-versatile",
            "llama-3.1-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
            "gemma-7b-it",
        ]

    st.markdown('<div class="model-label">🤖 Model</div>', unsafe_allow_html=True)
    cur = st.session_state.model_settings["model_name"]
    idx = available_models.index(cur) if cur in available_models else 0
    st.selectbox("Model", available_models, index=idx,
                 key="model_selector_key", on_change=on_model_change,
                 label_visibility="collapsed")

    st.markdown("<br>", unsafe_allow_html=True)

    # Input row
    c1, c2 = st.columns([6, 1])
    with c1:
        st.text_input("Message", placeholder="Ask me anything from your textbooks…",
                      key="user_input", label_visibility="collapsed")
    with c2:
        st.button("Send ↑", use_container_width=True, on_click=on_send, type="primary")

    # Toolbar pills
    st.markdown("""
    <div class="input-toolbar">
        <span class="toolbar-pill active">📚 Textbook RAG</span>
        <span class="toolbar-pill">🌐 Web Search</span>
        <span class="toolbar-pill">📎 Attach PDF</span>
        <span class="toolbar-hint">Answers grounded strictly in your textbooks</span>
    </div>
    """, unsafe_allow_html=True)


def process_user_query(query):
    st.session_state.messages.append({"role": "user", "content": query})

    is_ready, msg = st.session_state.rag_pipeline.is_ready()
    if not is_ready:
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"⚠️ System not ready: {msg}\n\nPlease configure your API keys and load documents first.",
            "sources": None,
        })
        return

    rag_placeholder = st.empty()

    try:
        rag_placeholder.markdown(render_rag_steps(1), unsafe_allow_html=True)
        time.sleep(0.5)
        rag_placeholder.markdown(render_rag_steps(2), unsafe_allow_html=True)
        time.sleep(0.4)
        rag_placeholder.markdown(render_rag_steps(3), unsafe_allow_html=True)

        with st.spinner(""):
            response = st.session_state.rag_pipeline.process_query(
                query,
                temperature=st.session_state.model_settings["temperature"],
                model_name=st.session_state.model_settings["model_name"],
                top_k=st.session_state.model_settings["top_k"],
            )

        rag_placeholder.markdown(render_rag_steps(4), unsafe_allow_html=True)
        time.sleep(0.4)
        rag_placeholder.empty()

        st.session_state.messages.append({
            "role": "assistant",
            "content": response.answer,
            "sources": response.sources,
        })

    except Exception as e:
        rag_placeholder.empty()
        st.session_state.messages.append({
            "role": "assistant",
            "content": f"❌ Error: {str(e)}\n\nPlease check your configuration and try again.",
            "sources": None,
        })


# ──────────────────────────────────────────────
# Documents page
# ──────────────────────────────────────────────

def render_documents_page():
    st.markdown("""
    <div class="page-header">
        <span class="page-title">📚 Textbooks</span>
        <span class="page-badge">📂 Document Manager</span>
    </div>
    """, unsafe_allow_html=True)

    if st.session_state.documents_loaded:
        stats = st.session_state.vector_store.get_stats()
        c1, c2, c3 = st.columns(3)
        c1.metric("Documents", len(stats.get("documents", {})))
        c2.metric("Total Chunks", stats.get("total_chunks", 0))
        c3.metric("Embedding Dim", stats.get("dimension", 0))

        st.markdown("---")
        st.markdown("**Loaded documents**")
        total = stats.get("total_chunks", 1)
        for name, cnt in stats.get("documents", {}).items():
            st.markdown(f"""
            <div class="doc-row">
                <div class="doc-name">📄 {name}</div>
                <div class="doc-meta">{cnt} chunks</div>
            </div>
            """, unsafe_allow_html=True)
            st.progress(min(cnt / total, 1.0))
    else:
        st.warning("No documents loaded yet. Process your textbooks below.")

    st.markdown("---")
    st.markdown("**Process new documents**")
    st.info(f"📁 Document directory: `{Config.DATA_DIR}`")
    if st.button("🔄  Process Documents", use_container_width=True, type="primary"):
        process_documents()


def process_documents():
    with st.spinner("Processing documents…"):
        try:
            processor = DocumentProcessor()
            pb = st.progress(0)
            status = st.empty()

            status.text("Loading documents…")
            pb.progress(0.2)
            chunks, embeddings = processor.process_all_documents()

            if not chunks or not embeddings:
                st.error("Failed to process documents!")
                return

            status.text("Building vector store…")
            pb.progress(0.6)
            vs = VectorStore()
            vs.add_documents(chunks, embeddings)

            status.text("Saving to disk…")
            pb.progress(0.85)
            vs.save_to_disk()

            pb.progress(1.0)
            status.text("Done!")

            st.session_state.vector_store = vs
            st.session_state.documents_loaded = True
            st.session_state.rag_pipeline = RAGPipeline(vs)

            st.success(f"✅ Processed {len(chunks)} chunks successfully!")
            time.sleep(1)
            st.rerun()
        except Exception as e:
            st.error(f"Error: {str(e)}")


# ──────────────────────────────────────────────
# Settings page
# ──────────────────────────────────────────────

def render_settings_page():
    st.markdown("""
    <div class="page-header">
        <span class="page-title">⚙️ Settings</span>
        <span class="page-badge">🔧 Configuration</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="settings-card">
        <div class="settings-card-title">API Configuration</div>
    """, unsafe_allow_html=True)

    api_key_cls = "api-badge-ok" if Config.API_KEY else "api-badge-err"
    api_key_txt = "Configured ✓" if Config.API_KEY else "Not set ✗"
    api_url_cls = "api-badge-ok" if Config.API_BASE_URL else "api-badge-err"
    api_url_txt = "Configured ✓" if Config.API_BASE_URL else "Not set ✗"

    st.markdown(f"""
        <div class="api-row">
            <span>API Key</span>
            <span class="{api_key_cls}">{api_key_txt}</span>
        </div>
        <div class="api-row">
            <span>Base URL</span>
            <span class="{api_url_cls}">{api_url_txt}</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.info("Update these values in your `.env` file or `config.py`.")

    st.markdown("---")
    st.markdown("**System information**")
    st.code(Config.get_summary(), language=None)


# ──────────────────────────────────────────────
# About page
# ──────────────────────────────────────────────

def render_about_page():
    st.markdown("""
    <div class="page-header">
        <span class="page-title">ℹ️ About</span>
        <span class="page-badge">🎓 AI Tutor v2.0</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <p style="color:#94a3b8;font-size:14px;line-height:1.7;max-width:620px;">
    An intelligent, interactive AI Tutor powered by Retrieval-Augmented Generation (RAG), 
    designed to help Grade 4 and Grade 5 students master their General Science curriculum.
    Answers are always grounded in the loaded textbooks — no hallucination, with full page citations.
    </p>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**Key features**")
    st.markdown("""
    <div class="feature-grid">
        <div class="feature-card">
            <span class="feature-icon">📚</span>
            <div class="feature-title">Document Processing</div>
            <div class="feature-desc">Automatically chunks and indexes large textbooks and educational PDFs.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🔍</span>
            <div class="feature-title">Semantic Search</div>
            <div class="feature-desc">Finds relevant concepts using FAISS vector similarity search.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🤖</span>
            <div class="feature-title">Anti-Hallucination</div>
            <div class="feature-desc">Strictly adheres to loaded educational material — no made-up facts.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">📖</span>
            <div class="feature-title">Page Citations</div>
            <div class="feature-desc">Every answer references the exact source page from your textbook.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">⚡</span>
            <div class="feature-title">Live RAG Pipeline</div>
            <div class="feature-desc">See Retrieve → Rank → Generate steps animate in real time.</div>
        </div>
        <div class="feature-card">
            <span class="feature-icon">🎛️</span>
            <div class="feature-title">Model Switching</div>
            <div class="feature-desc">Switch underlying AI models dynamically from the chat interface.</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("**Technology stack**")
    stack = [
        ("Frontend",         "Streamlit · Custom CSS"),
        ("Vector Database",  "FAISS"),
        ("Embeddings",       "Sentence Transformers (local)"),
        ("LLM",              "Groq · Llama 3.3 70B"),
        ("Document Parser",  "PyMuPDF · LangChain"),
    ]
    for role, tech in stack:
        st.markdown(f"""
        <div class="stack-item">
            <span class="stack-role">{role}</span>
            <span class="stack-tech">{tech}</span>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="course-block">
        <div class="course-label">Course information</div>
        <div class="course-value">🏛️ NUST · SMME</div>
        <div class="course-value">📂 Smart RAG Document Q&A System</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Prominent Developer Credit ──
    st.markdown("""
    <div style="
        padding: 24px;
        border-radius: 18px;
        border: 1px solid rgba(124,58,237,0.35);
        background: linear-gradient(135deg, rgba(124,58,237,0.12), rgba(79,70,229,0.08));
        text-align: center;
        margin-top: 8px;
    ">
        <div style="font-size:32px;margin-bottom:10px;">🌟</div>
        <div style="
            font-family:'Space Grotesk',sans-serif;
            font-size:11px;
            text-transform:uppercase;
            letter-spacing:0.12em;
            color:#7c3aed;
            font-weight:600;
            margin-bottom:6px;
        ">Developed with ❤️ by</div>
        <div style="
            font-family:'Space Grotesk',sans-serif;
            font-size:26px;
            font-weight:700;
            background:linear-gradient(135deg,#a78bfa,#818cf8,#60a5fa);
            -webkit-background-clip:text;
            -webkit-text-fill-color:transparent;
            background-clip:text;
            margin-bottom:8px;
        ">Fawad Ahmad</div>
        <div style="font-size:13px;color:#64748b;margin-bottom:14px;">
            AI Engineer · NUST SMME
        </div>
        <div style="display:flex;justify-content:center;gap:8px;flex-wrap:wrap;">
            <span style="
                padding:4px 14px;border-radius:20px;font-size:11px;font-weight:600;
                background:rgba(34,197,94,0.12);border:1px solid rgba(34,197,94,0.25);color:#86efac;
            ">🎓 NUST Graduate</span>
            <span style="
                padding:4px 14px;border-radius:20px;font-size:11px;font-weight:600;
                background:rgba(124,58,237,0.15);border:1px solid rgba(124,58,237,0.3);color:#a78bfa;
            ">🤖 RAG Specialist</span>
            <span style="
                padding:4px 14px;border-radius:20px;font-size:11px;font-weight:600;
                background:rgba(59,130,246,0.12);border:1px solid rgba(59,130,246,0.25);color:#93c5fd;
            ">🚀 Groq · Llama 3.3</span>
        </div>
    </div>
    <div class="version-badge" style="display:flex;justify-content:center;margin-top:12px;">
        🏷️ Version 2.0.0 · AI Tutor Edition · 2026
    </div>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Stub pages (Flashcards / Quiz / Progress)
# ──────────────────────────────────────────────

def render_stub_page(icon, title, description):
    st.markdown(f"""
    <div class="page-header">
        <span class="page-title">{icon} {title}</span>
    </div>
    <div style="
        padding: 48px 32px;
        border-radius: 18px;
        border: 1px dashed rgba(124,58,237,0.25);
        background: rgba(124,58,237,0.04);
        text-align: center;
        color: #64748b;
    ">
        <div style="font-size:48px;margin-bottom:16px;">{icon}</div>
        <div style="font-size:16px;font-weight:500;color:#94a3b8;margin-bottom:8px;">{title} — Coming Soon</div>
        <div style="font-size:13px;max-width:360px;margin:0 auto;line-height:1.6;">{description}</div>
    </div>
    """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Main
# ──────────────────────────────────────────────

def main():
    initialize_session_state()

    if not load_rag_system():
        st.error("Failed to initialise RAG system. Please check your configuration.")
        return

    render_sidebar()

    page = st.session_state.current_page

    if page == "chat":
        render_chat_page()
    elif page == "documents":
        render_documents_page()
    elif page == "settings":
        render_settings_page()
    elif page == "about":
        render_about_page()
    elif page == "flashcards":
        render_stub_page("🃏", "Flashcards",
                         "Auto-generated flashcards from your textbooks will appear here for quick revision before exams.")
    elif page == "quiz":
        render_stub_page("✏️", "Practice Quiz",
                         "Topic-based multiple-choice quizzes generated from your curriculum will be available here.")
    elif page == "progress":
        render_stub_page("📈", "My Progress",
                         "Track your study streaks, quiz scores, and topic mastery over time.")


if __name__ == "__main__":
    main()
