# AI Research Assistant

An AI-powered research companion that helps researchers, students, and developers analyze academic papers more efficiently. The application combines Large Language Models (LLMs), vector search, and an interactive web interface to automatically summarize papers, extract methodologies, answer questions, generate citations, and synthesize insights across multiple research papers.

---

![Banner](docs/images/banner.png)


The WebApp is hosted live on - https://ai-research-assistant-frontend-c296.onrender.com/


## Features

- 📄 **Upload research papers as PDF files**
- 🔗 **Import papers directly from arXiv**
- 🧠 **Generate Executive and Technical summaries**
- 💬 **Chat with uploaded papers using Retrieval-Augmented Generation (RAG)**
- 🗂️ **Interactive methodology flow visualization**
- 📊 **Extract datasets referenced in papers**
- 🔍 **Identify research gaps and future work**
- 📚 **Generate citations in:**
  - IEEE
  - APA
  - MLA
  - Chicago
  - BibTeX
- 📖 **Generate literature reviews across multiple uploaded papers**
- 🌙 **Modern responsive UI with Light/Dark mode**

---

## Tech Stack

### Frontend

- React
- TypeScript
- Vite
- Tailwind CSS
- React Flow
- Axios
- html2pdf.js
- Lucide React

### Backend

- FastAPI
- Python
- Uvicorn

### AI & NLP

- Groq API
- ChromaDB
- Vector Embeddings

### Document Processing

- PDFPlumber
- PyPDF2

---

## Project Architecture

```
                    +---------------------+
                    |    React Frontend   |
                    +----------+----------+
                               |
                         REST API Calls
                               |
                    +----------v----------+
                    |    FastAPI Backend  |
                    +----------+----------+
                               |
         +---------------------+----------------------+
         |                     |                      |
         |                     |                      |
    PDF Processing       LLM Services          Vector Store
(PyPDF2 / PDFPlumber)     (Groq Llama)         (ChromaDB)
         |                     |                      |
         +----------+----------+----------------------+
                    |
             Structured Responses
                    |
             React User Interface
```

---

## Project Structure

```
AI Research Assistant
│
├── backend
│   ├── app
│   │   ├── api
│   │   ├── core
│   │   ├── services
│   │   └── utils
│   ├── scripts
│   ├── requirements.txt
│   └── .env.example
│
├── frontend
│   ├── src
│   │   ├── components
│   │   ├── context
│   │   ├── pages
│   │   └── assets
│   ├── package.json
│   └── .env.example
│
├── docs
│   └── images
│
├── README.md
└── .gitignore
```

---

## Screenshots

> ![Home](docs/images/home.png)



> ![DashBoard](docs/images/dashboard.png)


## Work Flow & Architecture


> ![Work Flow](docs/images/struct1.png)



> ![Architecture](docs/images/struct2.png)

---

## Environment Variables

### Backend (`backend/.env`)

```env
GROQ_API_KEY=your_groq_api_key
CHROMA_PERSIST_DIRECTORY=./chroma_db
FRONTEND_URL=http://localhost:5173
```

---

### Frontend (`frontend/.env`)

```env
VITE_API_URL=http://localhost:8000
```

---

## Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd AI-Research-Assistant
```

---

### 2. Backend Setup

```bash
cd backend

python -m venv .venv
```

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run the backend

```bash
uvicorn app.main:app --reload
```

Backend runs on:

```
http://localhost:8000
```

---

### 3. Frontend Setup

```bash
cd frontend

npm install

npm run dev
```

Frontend runs on:

```
http://localhost:5173
```

---

## API Overview

| Endpoint | Description |
|----------|-------------|
| `/api/upload` | Upload research papers |
| `/api/chat` | Chat with uploaded papers |
| `/api/summary` | Generate summaries |
| `/api/analysis` | Extract research insights |
| `/api/literature` | Generate literature review |

---

## Future Improvements

- User authentication
- Persistent cloud database
- Multi-user workspaces
- Citation export to Word
- OCR support for scanned PDFs
- Additional LLM providers
- Streaming responses
- Docker deployment

---

