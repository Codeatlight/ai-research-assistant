# AI Research Assistant

![AI Research Assistant banner](docs/banner.png)

An AI research companion for academic papers. Upload a PDF or paste an arXiv link, and it summarizes the paper, answers questions about it using retrieval-augmented generation (RAG), maps its methodology as a flow diagram, finds research gaps and datasets, recommends related work, writes citations in five styles, and combines several papers into a literature review.

**Live demo: [ai-research-assistant-frontend-c296.onrender.com](https://ai-research-assistant-frontend-c296.onrender.com/)** (free hosting, so the first visit after a quiet spell takes about a minute while the server wakes; the site says so while it waits).

---

## Screenshots

![Landing page](docs/Home.png)

| A paper's summaries | Citations in five styles |
| --- | --- |
| ![Executive summary of the CLIP paper, with its title and authors read from arXiv](docs/PaperDetail.png) | ![IEEE, APA, MLA and Chicago citations for the CLIP paper](docs/Citations.png) |

![Dashboard: upload a PDF or paste an arXiv link](docs/Dashboard.png)

---

## Features

- **Upload** a PDF, or import a paper straight from an arXiv link
- **Executive and technical summaries**
- **Chat with the paper (RAG):** the paper is split into overlapping 1,000-character chunks, embedded with `all-MiniLM-L6-v2` into ChromaDB, and the four most relevant chunks ground each answer
- **Methodology visualizer:** the method's steps as an interactive React Flow diagram
- **Research gaps** and future-work opportunities
- **Datasets** the paper uses, plus related public datasets
- **Related papers:** similar, opposing, survey and foundational work
- **Citations** in IEEE, APA, MLA, Chicago and BibTeX
- **Literature review** across every uploaded paper
- Light and dark themes

### Getting the title and authors right

Citations are only as good as the title and authors behind them, and the first lines of a PDF are often a licence notice or a journal header. The app uses the best source available:

1. **arXiv imports:** the exact title, authors and year from arXiv's own records (`export.arxiv.org` API)
2. **Uploaded PDFs:** the title and author stored in the PDF file, when they look real
3. Otherwise the model reads the first page and returns them as JSON
4. As a last resort, the first substantial line that isn't a notice or header

---

## Tech stack

| Layer | Technologies |
| --- | --- |
| Frontend | React, TypeScript, Vite, Tailwind CSS, React Flow, Axios, Lucide icons |
| Backend | FastAPI, Uvicorn, Pydantic |
| AI | Groq (`openai/gpt-oss-20b` by default), LangChain, ChromaDB, Hugging Face sentence embeddings |
| Documents | pdfplumber, arXiv API |
| Hosting | Render (static site for the frontend, web service for the API) |

---

## Architecture

```text
React frontend (Render static site)
        |  REST (Axios)
        v
FastAPI backend (Render web service)
        |
        +-- PDF / arXiv ingestion ---- pdfplumber, arXiv API (title, authors, year)
        +-- Chunk + embed ------------ all-MiniLM-L6-v2 --> ChromaDB (vector search)
        +-- LLM features ------------- LangChain --> Groq (gpt-oss-20b)
                                       summaries, RAG chat, methodology, gaps,
                                       datasets, recommendations, citations, reviews
```

Model failures come back as clear messages rather than a generic error: a rate limit is reported as a rate limit (429), and an unavailable model or rejected key as a service problem (503).

---

## Project structure

```text
AI Research Assistant/
├── backend/
│   ├── app/
│   │   ├── api/routes/     # paper, summary, chat, literature, analysis
│   │   ├── core/           # settings, paper store
│   │   ├── services/       # extraction (PDF, arXiv), LLM service, vector store
│   │   └── main.py
│   ├── scripts/            # manual checks and documentation generator
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/     # chat, summaries, citations, methodology, server status
│   │   ├── pages/          # landing, dashboard, paper detail, history, literature review
│   │   └── context/        # theme
│   └── .env.example
└── docs/                   # screenshots
```

---

## Running it locally

You need Python 3.11, Node 20+ and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone https://github.com/Codeatlight/ai-research-assistant.git
cd ai-research-assistant/backend
python -m venv .venv
.venv\Scripts\activate          # Windows; use source .venv/bin/activate elsewhere
pip install -r requirements.txt
copy .env.example .env          # Windows; use cp elsewhere, then add your Groq key
uvicorn app.main:app --reload   # http://localhost:8000, API docs at /docs
```

```bash
# In a second terminal
cd frontend
npm install
npm run dev                     # http://localhost:5173
```

### Settings (`backend/.env`)

| Variable | Default | Purpose |
| --- | --- | --- |
| `GROQ_API_KEY` | (none) | Required for every AI feature |
| `GROQ_MODEL` | `openai/gpt-oss-20b` | Any Groq chat model; change it here if Groq retires a model |
| `CHROMA_PERSIST_DIRECTORY` | `./chroma_db` | Where the vector store is saved |
| `FRONTEND_URL` | `http://localhost:5173` | The only origin allowed by CORS |

The frontend reads `VITE_API_URL` (default `http://localhost:8000`).

---

## API

Interactive documentation is served at `/docs`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| `POST` | `/api/paper/upload` | Upload a PDF (`file`) or an arXiv link (`arxiv_url`) |
| `GET` | `/api/paper/{id}/metadata` | Title, authors and a text preview |
| `GET` | `/api/paper/{id}/methodology` | Methodology steps for the flow diagram |
| `GET` | `/api/paper/{id}/gaps` | Research gaps |
| `GET` | `/api/paper/{id}/datasets` | Datasets used and related datasets |
| `GET` | `/api/paper/{id}/recommendations` | Related papers in four groups |
| `GET` | `/api/paper/{id}/citations` | IEEE, APA, MLA, Chicago and BibTeX |
| `POST` | `/api/summary/generate` | Executive, technical or expert summary |
| `POST` | `/api/chat/ask` | Ask a question about a paper (RAG) |
| `POST` | `/api/analysis/methodology`, `/gaps`, `/datasets` | The same analyses for raw text |
| `GET` | `/api/literature/generate_all` | Literature review across all uploaded papers |

---

## Limitations and next steps

- Papers are kept in a simple file-based store and on the free host's disk, which resets on restart; a database would make them persistent.
- No user accounts: everyone using the demo shares one paper list.
- Scanned PDFs without a text layer aren't supported yet (no OCR).
- Answers aren't yet measured against a test set; a small question-and-answer evaluation would put a number on RAG quality.

## License

[MIT](LICENSE)
