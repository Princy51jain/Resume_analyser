import streamlit as st
from backend.pdf_ingestion import load_split_pdf
from backend.vector_store import create_vector_store
from backend.analysis import analyze_resume
import os
import re
import shutil


def extract_match_score(text: str):
    """Pull the first percentage value out of the analysis text."""
    match = re.search(r'(\d{1,3})\s*%', text)
    if match:
        return min(max(int(match.group(1)), 0), 100)
    return None


def extract_section(text: str, *keywords) -> str:
    """
    Extract a section from the LLM output by locating a heading that contains
    any of the provided keywords, then grabbing content until the next heading.
    """
    for kw in keywords:
        pattern = (
            r'\*{0,2}'           # optional bold markers
            + re.escape(kw)
            + r'[^\n]*\*{0,2}'  # rest of heading line
            + r'\n(.*?)'         # capture content
            + r'(?=\n---|\n\*{1,2}[A-Z]|\Z)'  # stop at next section or end
        )
        m = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        if m:
            return m.group(1).strip()
    return ""


def render_main_app():

    # ── Custom CSS ────────────────────────────────────────────
    st.markdown("""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

        html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

        /* Sidebar */
        [data-testid="stSidebar"] {
            min-width: 27%;
            max-width: 27%;
            background: linear-gradient(160deg, #0f172a 0%, #1e293b 100%);
        }
        [data-testid="stSidebar"] * { color: #e2e8f0 !important; }
        [data-testid="stSidebar"] .stTextArea textarea {
            background: #1e293b !important;
            border: 1px solid #334155 !important;
            color: #cbd5e1 !important;
            font-size: 0.83rem;
            border-radius: 8px;
        }
        [data-testid="stSidebar"] .stFileUploader {
            border: 2px dashed #475569;
            border-radius: 10px;
            padding: 6px;
        }

        /* Analyze button */
        .stButton > button {
            background: linear-gradient(135deg, #2563eb, #4f46e5);
            color: white !important;
            border: none;
            border-radius: 8px;
            padding: 0.55rem 1.2rem;
            font-weight: 600;
            font-size: 0.95rem;
            width: 100%;
            transition: all 0.2s ease;
            box-shadow: 0 4px 14px rgba(79, 70, 229, 0.35);
        }
        .stButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 6px 18px rgba(79, 70, 229, 0.5);
        }

        /* Score card */
        .score-card {
            border-radius: 16px;
            padding: 1.6rem 2rem;
            margin-bottom: 1.2rem;
            text-align: center;
            border: 1px solid #e2e8f0;
        }
        .score-number { font-size: 4.5rem; font-weight: 700; line-height: 1; }
        .score-verdict {
            font-size: 1rem; font-weight: 500;
            margin-top: 0.4rem; letter-spacing: 0.02em;
        }

        /* Welcome card */
        .welcome-card {
            background: linear-gradient(135deg, #eff6ff, #eef2ff);
            border: 1px solid #c7d2fe;
            border-radius: 16px;
            padding: 2rem 2.2rem;
            margin-top: 0.5rem;
        }
        .step { display:flex; align-items:center; gap:10px; padding:0.5rem 0; font-size:1rem; color:#374151; }

        /* Tabs */
        .stTabs [data-baseweb="tab"] { font-size: 0.85rem; font-weight: 500; }

        /* Progress bar */
        .stProgress > div > div { border-radius: 99px; }
        </style>
    """, unsafe_allow_html=True)

    # ── Sidebar ───────────────────────────────────────────────
    with st.sidebar:
        st.markdown("### 📄 Resume")
        resume_file = st.file_uploader(
            "Upload PDF", type="pdf", label_visibility="collapsed"
        )

        st.markdown("### 💼 Job Description")
        job_description = st.text_area(
            "Paste job description",
            height=310,
            placeholder="Paste the full job description here...",
            label_visibility="collapsed",
        )

        st.markdown("---")

        analyze_clicked = False
        if resume_file and job_description:
            analyze_clicked = st.button("🔍  Analyze Resume")
        else:
            st.info("Upload a resume and paste a job description to get started.")

    # ── Run analysis when button clicked ─────────────────────
    if analyze_clicked:
        with st.spinner("📄 Reading resume..."):
            temp_dir = "temp"
            os.makedirs(temp_dir, exist_ok=True)
            file_path = os.path.join(temp_dir, resume_file.name)
            with open(file_path, "wb") as f:
                f.write(resume_file.getbuffer())
            resume_docs, resume_chunks = load_split_pdf(file_path)
            shutil.rmtree(temp_dir)

        with st.spinner("🧠 Building vector index..."):
            st.session_state.vector_store = create_vector_store(resume_chunks)

        with st.spinner("🤖 Running AI analysis..."):
            full_resume = " ".join([d.page_content for d in resume_docs])
            st.session_state.analysis = analyze_resume(full_resume, job_description)
            st.session_state.resume_name = resume_file.name
            # Clear previous chat when a new resume is analyzed
            st.session_state.pop("messages", None)
            st.session_state.pop("store", None)

        st.rerun()

    # ── Results view ──────────────────────────────────────────
    if "analysis" in st.session_state:
        text = st.session_state.analysis
        name = st.session_state.get("resume_name", "Resume")

        st.markdown(f"## 📊 Analysis — `{name}`")

        # Score card
        score = extract_match_score(text)
        if score is not None:
            if score >= 75:
                bg, fg, verdict = "#f0fdf4", "#16a34a", "Strong Match 🚀"
            elif score >= 50:
                bg, fg, verdict = "#fffbeb", "#d97706", "Moderate Match ⚡"
            else:
                bg, fg, verdict = "#fef2f2", "#dc2626", "Needs Work 🔧"

            st.markdown(f"""
                <div class="score-card" style="background:{bg};">
                    <div class="score-number" style="color:{fg};">{score}%</div>
                    <div class="score-verdict" style="color:{fg};">{verdict}</div>
                </div>
            """, unsafe_allow_html=True)
            st.progress(score / 100)
            st.markdown("")

        # Tabbed sections
        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "✅ Strengths", "❌ Gaps", "✍️ Suggestions", "🎯 ATS Tips", "🧑‍💼 Recruiter"
        ])

        sections = {
            "matched":     extract_section(text, "MATCHED SKILLS", "STRENGTHS"),
            "missing":     extract_section(text, "MISSING SKILLS", "GAPS"),
            "suggestions": extract_section(text, "IMPROVEMENT SUGGESTIONS", "SUGGESTIONS"),
            "ats":         extract_section(text, "ATS OPTIMIZATION", "ATS TIPS"),
            "recruiter":   extract_section(text, "RECRUITER NOTES", "RECRUITER"),
        }

        fallback = "_Section not found in analysis output._"
        with tab1: st.markdown(sections["matched"]     or fallback)
        with tab2: st.markdown(sections["missing"]     or fallback)
        with tab3: st.markdown(sections["suggestions"] or fallback)
        with tab4: st.markdown(sections["ats"]         or fallback)
        with tab5: st.markdown(sections["recruiter"]   or fallback)

        with st.expander("📄 Full Raw Analysis"):
            st.markdown(text)

        st.markdown("---")
        if st.button("🔄 Start New Analysis"):
            for key in ["analysis", "vector_store", "messages", "store", "resume_name"]:
                st.session_state.pop(key, None)
            st.rerun()

    # ── Welcome screen ────────────────────────────────────────
    else:
        st.markdown("""
            <div class="welcome-card">
                <h2 style="margin-top:0; color:#1e40af;">👋 Welcome to Resume Analyzer</h2>
                <p style="color:#4b5563; font-size:1.05rem; margin-bottom:1.2rem;">
                    AI-powered resume screening, skill-gap analysis, and ATS optimization — all in one place.
                </p>
                <hr style="border-color:#c7d2fe; margin:0.8rem 0 1rem;">
                <div class="step">📄 <b>Step 1</b>&nbsp;— Upload a resume PDF in the sidebar</div>
                <div class="step">💼 <b>Step 2</b>&nbsp;— Paste the target job description</div>
                <div class="step">🔍 <b>Step 3</b>&nbsp;— Click <b>Analyze Resume</b></div>
                <div class="step">💬 <b>Step 4</b>&nbsp;— Chat with the resume in the right panel</div>
            </div>
        """, unsafe_allow_html=True)

        st.markdown("### ✨ What you'll get")
        c1, c2, c3 = st.columns(3)
        with c1:
            st.info("**📊 Match Score**\nPercentage fit between the resume and the job description")
        with c2:
            st.info("**🔧 Gap Analysis**\nMissed skills + actionable improvement & ATS tips")
        with c3:
            st.info("**💬 Resume Chat**\nRAG-powered Q&A — ask anything about the candidate")