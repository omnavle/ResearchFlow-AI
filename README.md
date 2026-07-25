<div align="center">

# 🔬 ResearchFlow AI

### **Multi-Agent AI Research Assistant**

ResearchFlow AI is an intelligent research assistant that automates the entire research workflow. Ask a question, optionally upload PDFs, and multiple AI agents collaborate to search the web, analyze documents, retrieve relevant knowledge, generate a structured report, and critique the final output before presenting it through a real-time streaming interface.

<p>
  <img src="https://img.shields.io/badge/React-Vite-61DAFB?style=for-the-badge&logo=react"/>
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi"/>
  <img src="https://img.shields.io/badge/LangGraph-AI-black?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/LangChain-blue?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql"/>
  <img src="https://img.shields.io/badge/ChromaDB-VectorDB-purple?style=for-the-badge"/>
  <img src="https://img.shields.io/badge/Groq-LLM-red?style=for-the-badge"/>
</p>

**React • FastAPI • LangGraph • LangChain • PostgreSQL • ChromaDB • HuggingFace Embeddings • Groq**

</div>

---

# 📖 Overview

ResearchFlow AI is a full-stack AI-powered research assistant built using **LangGraph multi-agent orchestration** and **Retrieval-Augmented Generation (RAG)**.

Instead of relying on a single LLM response, the system coordinates multiple specialized AI agents that plan the research, search the web, analyze uploaded PDFs, retrieve contextual information, write a professional report, and critique the generated output before presenting it to the user.

The entire workflow is streamed live to the frontend using **Server-Sent Events (SSE)**, allowing users to watch each research stage in real time.

---

# ✨ Features

- 🔍 AI-Powered Research Assistant
- 🌐 Live Web Search (Tavily + DuckDuckGo)
- 📄 PDF Upload & Document Analysis
- 🤖 Multi-Agent Workflow using LangGraph
- 🧠 Retrieval-Augmented Generation (RAG)
- 📚 ChromaDB Semantic Search
- 📝 AI Generated Research Reports
- ✅ Critic Agent for Report Review
- ⚡ Real-Time Streaming (Server-Sent Events)
- 📥 Export Research Reports as PDF
- 📂 Research History (PostgreSQL)
- 📱 Responsive React Interface

---

# 🛠 Tech Stack

| Frontend | Backend | AI | Database |
|-----------|-----------|-----------|-----------|
| React (Vite) | FastAPI | LangChain | PostgreSQL |
| TypeScript | Python | LangGraph | ChromaDB |
| Tailwind CSS | SQLAlchemy | Groq API | |
| React Markdown | Uvicorn | HuggingFace Embeddings | |
| jsPDF | Pydantic | Tavily Search | |

---

# 🏛 System Architecture

```text
                   User Research Query
                            │
                            ▼
                  Planner Agent
                            │
        ┌───────────┬─────────────┬─────────────┐
        ▼           ▼             ▼
 Search Agent   PDF Reader   Vector Retrieval
        │           │             │
        └───────────┴─────────────┘
                    │
                    ▼
          Knowledge Aggregator
                    │
                    ▼
              Writer Agent
                    │
                    ▼
              Critic Agent
                    │
                    ▼
           Final Research Report
                    │
                    ▼
          React Streaming Interface
```

---

# 📸 Screenshots

## 🏠 Dashboard

```text
docs/images/dashboard.png
```

---

## 📄 Generated Report

```text
docs/images/report.png
```

---

# ⚙ Installation

## Clone Repository

```bash
git clone https://github.com/yourusername/researchflow-ai.git

cd researchflow-ai
```

---

## Backend Setup

```bash
cd backend

python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

pip install -r requirements.txt
```

Create a `.env`

```env
DATABASE_URL=postgresql://username:password@localhost:5432/researchflow

GROQ_API_KEY=your_groq_api_key

TAVILY_API_KEY=your_tavily_api_key
```

Run Backend

```bash
uvicorn app.main:app --reload
```

Backend

```
http://localhost:8000
```

Swagger Documentation

```
http://localhost:8000/docs
```

---

## Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

Frontend

```
http://localhost:5173
```

---

# 🧠 LangGraph Multi-Agent Workflow

```text
                    User Question
                          │
                          ▼
                  Planner Agent
                          │
          ┌───────────────┼───────────────┐
          ▼               ▼               ▼
   Search Agent     PDF Reader     Vector Retriever
          │               │               │
          └───────────────┼───────────────┘
                          ▼
              Knowledge Aggregator
                          │
                          ▼
                   Writer Agent
                          │
                          ▼
                   Critic Agent
                          │
                          ▼
              Final Markdown Report
                          │
                          ▼
             Stream Response to React UI
```
