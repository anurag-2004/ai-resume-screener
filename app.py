import streamlit as st
import pandas as pd
import json
import os
from dotenv import load_dotenv

from utils import extract_text_from_uploaded, infer_candidate_name
from graph import run_screening

# Load API key from .env file
load_dotenv()
api_key = os.getenv("MISTRAL_API_KEY", "")


# ─── Page Config ─────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Resume Screener",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display&family=DM+Sans:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    h1, h2, h3 {
        font-family: 'DM Serif Display', serif !important;
    }

    .stApp {
        background-color: #0f1117;
        color: #e8e8e8;
    }

    .metric-card {
        background: linear-gradient(135deg, #1a1d27, #22263a);
        border: 1px solid #2e3350;
        border-radius: 12px;
        padding: 20px;
        text-align: center;
        margin-bottom: 10px;
    }

    .score-pill {
        display: inline-block;
        padding: 4px 14px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.5px;
    }

    .strong-fit { background: #0d3d2e; color: #34d399; border: 1px solid #34d399; }
    .moderate-fit { background: #3a2d0a; color: #fbbf24; border: 1px solid #fbbf24; }
    .not-fit { background: #3a0d0d; color: #f87171; border: 1px solid #f87171; }

    .candidate-card {
        background: #1a1d27;
        border: 1px solid #2e3350;
        border-radius: 14px;
        padding: 22px 26px;
        margin-bottom: 16px;
    }

    .rank-badge {
        font-size: 2rem;
        font-weight: 700;
        color: #818cf8;
        font-family: 'DM Serif Display', serif;
    }

    .sidebar .stTextInput input {
        background: #1a1d27;
        color: white;
        border: 1px solid #3b4268;
    }

    div[data-testid="stSidebar"] {
        background-color: #12151f;
        border-right: 1px solid #1e2235;
    }

    .stButton > button {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 10px 24px;
        font-weight: 600;
        font-size: 0.95rem;
        width: 100%;
        transition: opacity 0.2s;
    }

    .stButton > button:hover {
        opacity: 0.88;
    }

    .stTextArea textarea {
        background: #1a1d27;
        color: #ffffff;
        border: 1px solid #2e3350;
        border-radius: 8px;
        caret-color: #ffffff;
    }

    .stTextArea textarea::placeholder {
        color: #6b7280 !important;
        opacity: 1 !important;
    }

    .stTextArea label {
        color: #e8e8e8 !important;
    }

    .stFileUploader {
        background: #1a1d27;
        border: 1px dashed #3b4268;
        border-radius: 10px;
        padding: 10px;
    }
            
    /* File uploader text */
    [data-testid="stFileUploader"] label {
        color: #ffffff !important;
    }

    [data-testid="stFileUploader"] section {
        background: #1a1d27 !important;
        border: 1px dashed #3b4268 !important;
        border-radius: 10px !important;
    }

    [data-testid="stFileUploader"] section > div {
        color: #e8e8e8 !important;
    }

    /* "Drag and drop" and "Browse files" text */
    [data-testid="stFileUploaderDropzone"] span {
        color: #9ca3af !important;
    }

    [data-testid="stFileUploaderDropzone"] button {
        background: #2e3350 !important;
        color: #ffffff !important;
        border: 1px solid #4b5380 !important;
        border-radius: 6px !important;
    }

    /* Uploaded file name text */
    [data-testid="stFileUploaderFile"] {
        color: #e8e8e8 !important;
    }
            
</style>
""", unsafe_allow_html=True)


# ─── Sidebar ──────────────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown("## 🧠 AI Resume Screener")
    st.markdown("---")
    st.markdown("**Powered by Mistral + LangGraph**")
    st.markdown(" ")

    if api_key:
        st.markdown("**Status:** 🟢 API Key Loaded")
    else:
        st.markdown("**Status:** 🔴 API Key Missing")
        st.caption("Add MISTRAL_API_KEY to your .env file")

    st.markdown("---")
    st.markdown("**How it works:**")
    st.markdown("""
1. Paste your **Job Description**
2. Upload **resumes** (PDF or TXT)
3. Click **Run Screening**
4. Get ranked candidates with scores, strengths, gaps & recommendations
    """)

    st.markdown("---")
    st.caption("Built with LangChain · LangGraph · Mistral · Streamlit")


# ─── Main UI ──────────────────────────────────────────────────────────────────

st.markdown("# AI Resume Screening System")
st.markdown("Instantly score, rank and evaluate candidates against your job description.")
st.markdown("---")

col1, col2 = st.columns([1.1, 0.9], gap="large")

with col1:
    st.markdown("### 📋 Job Description")
    jd_text = st.text_area(
        label="Paste the full job description here",
        height=300,
        placeholder="""e.g.
We are hiring a Data Analyst with:
- 2+ years of experience
- Strong SQL and Python skills
- Experience with Tableau or Power BI
- Excellent communication skills
...
        """
    )

with col2:
    st.markdown("### 📄 Upload Resumes")
    uploaded_files = st.file_uploader(
        label="Upload one or more resumes",
        type=["pdf", "txt"],
        accept_multiple_files=True,
        help="Supports PDF and TXT files"
    )

    if uploaded_files:
        st.success(f"✅ {len(uploaded_files)} resume(s) uploaded")
        for f in uploaded_files:
            st.markdown(f"- `{f.name}`")

st.markdown(" ")
run_col1, run_col2, run_col3 = st.columns([1, 1, 1])
with run_col2:
    run_btn = st.button("🚀 Run Screening", use_container_width=True)


# ─── Run Pipeline ─────────────────────────────────────────────────────────────

if run_btn:
    # Validations
    if not api_key:
        st.error("❌ MISTRAL_API_KEY not found. Add it to your .env file.")
        st.stop()
    if not jd_text.strip():
        st.error("❌ Please paste a job description.")
        st.stop()
    if not uploaded_files:
        st.error("❌ Please upload at least one resume.")
        st.stop()

    # Parse resumes
    resumes = []
    for f in uploaded_files:
        text = extract_text_from_uploaded(f)
        name = infer_candidate_name(f.name, text)
        resumes.append({"name": name, "text": text})

    # Run LangGraph pipeline
    with st.spinner("🔍 Analyzing resumes with Mistral... This may take a moment."):
        try:
            result = run_screening(
                api_key=api_key,
                job_description=jd_text,
                resumes=resumes
            )
        except Exception as e:
            st.error(f"❌ Pipeline error: {e}")
            st.stop()

    if result.get("error"):
        st.error(f"❌ {result['error']}")
        st.stop()

    evaluations = result.get("evaluations", [])
    ranked = result.get("ranked_results", [])

    st.markdown("---")
    st.markdown("## 📊 Results")

    # ── Summary Metrics ────────────────────────────────────────────────────────
    total = len(evaluations)
    strong = sum(1 for e in evaluations if e.get("recommendation") == "Strong Fit")
    moderate = sum(1 for e in evaluations if e.get("recommendation") == "Moderate Fit")
    not_fit = sum(1 for e in evaluations if e.get("recommendation") == "Not Fit")

    m1, m2, m3, m4 = st.columns(4)
    for col, label, value, color in [
        (m1, "Total Screened", total, "#818cf8"),
        (m2, "Strong Fit", strong, "#34d399"),
        (m3, "Moderate Fit", moderate, "#fbbf24"),
        (m4, "Not Fit", not_fit, "#f87171"),
    ]:
        col.markdown(f"""
        <div class="metric-card">
            <div style="font-size:2rem;font-weight:700;color:{color}">{value}</div>
            <div style="font-size:0.85rem;color:#9ca3af;margin-top:4px">{label}</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown(" ")

    # ── Tabs: Ranked View + Table View + Raw JSON ─────────────────────────────
    tab1, tab2, tab3 = st.tabs(["🏆 Ranked Candidates", "📋 Table View", "🔧 Raw JSON"])

    # Tab 1: Ranked Cards
    with tab1:
        if ranked:
            for candidate in ranked:
                rank = candidate.get("rank", "-")
                name = candidate.get("candidate_name", "Unknown")
                score = candidate.get("score", 0)
                rec = candidate.get("recommendation", "")
                one_liner = candidate.get("one_liner", "")

                # Find full evaluation for this candidate
                eval_data = next(
                    (e for e in evaluations if e.get("candidate_name") == name),
                    {}
                )
                strengths = eval_data.get("strengths", [])
                gaps = eval_data.get("gaps", [])
                summary = eval_data.get("summary", one_liner)

                # Pill class
                pill_class = {
                    "Strong Fit": "strong-fit",
                    "Moderate Fit": "moderate-fit",
                    "Not Fit": "not-fit",
                }.get(rec, "not-fit")

                # Score color
                score_color = "#34d399" if score >= 75 else "#fbbf24" if score >= 55 else "#f87171"

                st.markdown(f"""
                <div class="candidate-card">
                    <div style="display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:10px">
                        <div style="display:flex;align-items:center;gap:16px">
                            <span class="rank-badge">#{rank}</span>
                            <div>
                                <div style="font-size:1.2rem;font-weight:600;color:#e8e8e8">{name}</div>
                                <span class="score-pill {pill_class}">{rec}</span>
                            </div>
                        </div>
                        <div style="text-align:right">
                            <div style="font-size:2.2rem;font-weight:700;color:{score_color};line-height:1">{score}</div>
                            <div style="font-size:0.75rem;color:#9ca3af">/ 100</div>
                        </div>
                    </div>
                    <div style="margin-top:14px;font-size:0.88rem;color:#9ca3af;font-style:italic">{summary}</div>
                    <div style="display:flex;gap:24px;margin-top:16px;flex-wrap:wrap">
                        <div style="flex:1;min-width:200px">
                            <div style="font-size:0.75rem;font-weight:600;color:#34d399;text-transform:uppercase;letter-spacing:0.8px;margin-bottom:6px">✅ Strengths</div>
                            {''.join(f'<div style="font-size:0.85rem;color:#d1d5db;margin-bottom:3px">• {s}</div>' for s in strengths)}
                        </div>
                        <div style="flex:1;min-width:200px">
                            <div style="font-size:0.75rem;font-weight:600;color:#f87171;text-transform:uppercase;letter-spacing:0.8px;margin-bottom:6px">⚠️ Gaps</div>
                            {''.join(f'<div style="font-size:0.85rem;color:#d1d5db;margin-bottom:3px">• {g}</div>' for g in gaps)}
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No ranked results available.")

    # Tab 2: Table View
    with tab2:
        if evaluations:
            table_data = []
            for e in sorted(evaluations, key=lambda x: x.get("score", 0), reverse=True):
                table_data.append({
                    "Candidate": e.get("candidate_name", ""),
                    "Score": e.get("score", 0),
                    "Recommendation": e.get("recommendation", ""),
                    "Strengths": " | ".join(e.get("strengths", [])),
                    "Gaps": " | ".join(e.get("gaps", [])),
                })
            df = pd.DataFrame(table_data)
            st.dataframe(df, use_container_width=True, hide_index=True)

            # Download CSV
            csv = df.to_csv(index=False)
            st.download_button(
                label="⬇️ Download as CSV",
                data=csv,
                file_name="resume_screening_results.csv",
                mime="text/csv"
            )

    # Tab 3: Raw JSON
    with tab3:
        st.markdown("**Full Evaluations:**")
        st.json(evaluations)
        st.markdown("**Ranked Results:**")
        st.json(ranked)