# 📄 Resume Analyzer

An AI-powered resume screening and analysis tool built with **Streamlit**, **LangChain**, **Groq (Mistral)**, and **FAISS**. Upload a resume, paste a job description, and get instant compatibility analysis — plus a conversational Q&A interface to interrogate the resume.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📊 Match Score | Percentage compatibility score with color-coded verdict |
| ✅ Skill Matching | Lists matched skills and strengths from the resume |
| ❌ Gap Analysis | Highlights missing skills and qualifications |
| ✍️ Improvement Tips | Actionable suggestions to strengthen the resume |
| 🎯 ATS Optimization | Tips to pass Applicant Tracking System filters |
| 🧑‍💼 Recruiter Notes | Summarized hiring-manager perspective |
| 💬 Resume Chat | RAG-powered Q&A to ask anything about the candidate |

---

## 🧠 Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| LLM | Groq API — Mistral Saba 24B (via LangChain) |
| Embeddings | HuggingFace `sentence-transformers/all-mpnet-base-v2` |
| Vector Store | FAISS (local, in-memory) |
| PDF Parsing | LangChain `PyPDFLoader` |
| RAG | LangChain Conversational Retrieval Chain |

---

## 📁 Project Structure

```
resume-analyzer/
├── app.py                    # Entry point — Streamlit page config & layout
├── requirements.txt
├── .env                      # Your API keys (not committed to git)
├── resume_analyzer_logo.png
│
├── backend/
│   ├── __init__.py
│   ├── analysis.py           # LLM prompt & structured analysis logic
│   ├── pdf_ingestion.py      # PDF loading and chunking
│   └── vector_store.py       # FAISS vector store creation
│
└── frontend/
    ├── __init__.py
    ├── main_app.py           # Upload, analysis display, score card, tabs
    └── chat_interface.py     # RAG-powered conversational chat panel
```

---

## ⚙️ Setup & Installation

### 1. Clone the repository
```bash
git clone https://github.com/your-username/resume-analyzer.git
cd resume-analyzer
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv venv
source venv/bin/activate      # macOS/Linux
venv\Scripts\activate         # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Add your Groq API key

Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key_here
```

> 🔑 Get a **free** Groq API key at [console.groq.com](https://console.groq.com) — no credit card required.

### 5. Run the app
```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`.

---

## 🚀 How It Works

1. **Upload** — A PDF resume is loaded and split into overlapping text chunks
2. **Embed** — Chunks are embedded using a HuggingFace sentence-transformer model
3. **Index** — Embeddings are stored in a local FAISS vector index for fast similarity search
4. **Analyze** — The full resume text is sent to the Groq LLM with a structured prompt that extracts match score, skill gaps, ATS tips, and improvement suggestions
5. **Chat** — User questions are reformulated using chat history, relevant chunks are retrieved from FAISS, and the LLM answers using only the resume context

---

## 🔑 Environment Variables

| Variable | Required | Description |
|---|---|---|
| `GROQ_API_KEY` | ✅ Yes | Your Groq API key (free at console.groq.com) |

---

## 📌 Notes

- The HuggingFace embedding model (`all-mpnet-base-v2`) downloads automatically on first run (~420 MB). Subsequent runs use the cached model.
- The FAISS index is stored in memory only — it is rebuilt each time a new resume is uploaded.
- Add `__init__.py` files inside `backend/` and `frontend/` folders so Python treats them as packages.