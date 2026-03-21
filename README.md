# 🧠 AI Resume Screening System

An intelligent, automated resume screening system built with **LangChain**, **LangGraph**, **Mistral AI**, and **Streamlit**. Upload multiple resumes against a job description and instantly get scored, ranked candidates with strengths, gaps, and hiring recommendations.

---

## ✨ Features

- 📄 Upload multiple resumes (PDF or TXT)
- 📋 Paste any job description
- 🤖 AI-powered analysis using Mistral LLM
- 📊 Match score (0–100) per candidate
- 🏆 Automatic candidate ranking
- ✅ Key strengths & ⚠️ gaps per candidate
- 🎯 Final recommendation: `Strong Fit` / `Moderate Fit` / `Not Fit`
- 📥 Download results as CSV
- 🔁 Structured LangGraph pipeline with validation & error handling

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| LLM | Mistral AI (`mistral-small-latest`) |
| Orchestration | LangGraph + LangChain |
| UI | Streamlit |
| PDF Parsing | PyMuPDF |
| Language | Python 3.12 |

---

## 🧱 Project Structure

```
resume_screener/
├── app.py           # Streamlit UI
├── graph.py         # LangGraph pipeline
├── nodes.py         # Pipeline node functions + State schema
├── prompts.py       # Mistral prompt templates
├── utils.py         # PDF/TXT parsing & helper functions
├── requirements.txt # Dependencies
├── .env             # Local API key (never pushed to GitHub)
└── .gitignore       # Ignores .env, venv, pycache
```

---

## ⚙️ How It Works

```
User Input (JD + Resumes)
        ↓
┌─────────────────────────┐
│   LangGraph Pipeline    │
│                         │
│  1. validate_inputs     │  ← checks JD and resumes exist
│         ↓               │
│  2. analyze_resumes     │  ← calls Mistral per resume → JSON eval
│         ↓               │
│  3. rank_candidates     │  ← calls Mistral to rank all candidates
└─────────────────────────┘
        ↓
  Streamlit UI renders results
  (Ranked cards + Table + CSV export)
```

---

## 📦 Installation & Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/ai-resume-screener.git
cd ai-resume-screener
```

### 2. Create and activate virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up your API key

Create a `.env` file in the project root:

```env
MISTRAL_API_KEY=your_actual_mistral_api_key_here
```

> Get your free Mistral API key at [console.mistral.ai](https://console.mistral.ai)

### 5. Run the app

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`

---

## 🖥️ Usage

1. Open the app in your browser
2. Paste the **Job Description** in the left panel
3. Upload one or more **resumes** (PDF or TXT) in the right panel
4. Click **🚀 Run Screening**
5. View results in 3 tabs:
   - 🏆 **Ranked Candidates** — visual cards with score, strengths, gaps
   - 📋 **Table View** — sortable table with CSV download
   - 🔧 **Raw JSON** — full LLM output for debugging

---

## 📊 Sample Output

| Candidate | Score | Recommendation | Strengths | Gaps |
|---|---|---|---|---|
| John Doe | 85 | Strong Fit | Strong SQL, Python, 3yr exp | No Power BI experience |
| Jane Smith | 67 | Moderate Fit | Good communication, Tableau | Weak Python, no SQL |
| Alex Roy | 42 | Not Fit | Basic Excel skills | No relevant experience |

---

## 🔒 Security

- API key is stored in `.env` locally and **never committed to GitHub**
- `.gitignore` explicitly blocks `.env`, `venv/`, and `__pycache__/`
- On Streamlit Cloud, the key is stored in encrypted **Secrets**

---

## ☁️ Deployment (Streamlit Cloud)

1. Push your code to GitHub (without `.env`)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub repo
4. Set your secret in **Advanced Settings → Secrets**:
   ```toml
   MISTRAL_API_KEY = "your_actual_mistral_api_key_here"
   ```
5. Click **Deploy** 🎉

---

## 🔮 Future Improvements

- [ ] Support DOCX resume format
- [ ] Add email notification after screening
- [ ] Integrate with ATS systems (Workday, Greenhouse)
- [ ] Batch processing for large resume pools
- [ ] Interview question generator based on candidate gaps

---

## 👨‍💻 Author

Built as part of an AI Engineering assessment.

> **Tools used:** LangChain · LangGraph · Mistral AI · Streamlit · PyMuPDF · Python

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).
