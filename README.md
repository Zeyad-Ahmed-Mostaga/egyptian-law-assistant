# 🏛️ Egyptian Smart Legal Advisor

An intelligent legal consultation system powered by Retrieval-Augmented Generation (RAG) technology, specializing in Egyptian law and providing accurate legal guidance based on official legal documents.

---

## 📋 Overview

The Egyptian Smart Legal Advisor is an advanced AI-powered platform designed to deliver precise legal consultations grounded in authoritative Egyptian legal sources:

- **Egyptian Constitution (2019 Amendment)**
- **Egyptian Civil Law**
- **Egyptian Criminal Procedures Law**

### Technology Stack

The system leverages state-of-the-art artificial intelligence technologies to ensure accuracy and relevance:

- **Cohere Embed-Multilingual-v3.0** — Multilingual text embeddings for semantic search
- **Cohere Rerank-Multilingual-v3.0** — Advanced result re-ranking for optimal relevance
- **Groq LLaMA 3.3 70B** — High-performance large language model for response generation
- **ChromaDB** — Vector database for efficient legal document storage and retrieval

---

## 🏗️ System Architecture

The system follows a modern RAG (Retrieval-Augmented Generation) pipeline architecture:

```
User Browser (HTML/CSS/JS)
        ↕ HTTP/SSE
FastAPI Backend
        ↕
    ┌───────────────────────────────┐
    │  Question → normalize_arabic  │
    │       ↓                       │
    │  Cohere Embed (query)         │
    │       ↓                       │
    │  ChromaDB (top-10 retrieve)   │
    │       ↓                       │
    │  Cohere Rerank (top-4)        │
    │       ↓                       │
    │  Groq LLaMA 3.3 70B (stream)  │
    │       ↓                       │
    │  Streamed Answer + Sources    │
    └───────────────────────────────┘
```

**Pipeline Flow:**
1. User question is normalized (Arabic text processing)
2. Query embedding generated using Cohere
3. Top 10 relevant chunks retrieved from ChromaDB
4. Results re-ranked to top 4 most relevant using Cohere Rerank
5. LLM generates streaming response with legal citations
6. Answer and source documents returned to user

---

## 📁 Project Structure

```
Legal-Assistant/
│
├── backend/                    # FastAPI backend application
│   ├── __init__.py
│   ├── main.py                # FastAPI app & API endpoints
│   ├── config.py              # Configuration & constants
│   ├── ingestion.py           # PDF loading & text chunking
│   ├── vectorstore.py         # ChromaDB vector database management
│   ├── retriever.py           # Cohere retriever & re-ranker
│   ├── rag_chain.py           # LangChain RAG pipeline
│   └── models.py              # Pydantic data models
│
├── frontend/                   # Pure HTML/CSS/JS frontend
│   ├── index.html             # Main user interface
│   ├── css/
│   │   └── style.css          # Application styling
│   └── js/
│       └── app.js             # Frontend application logic
│
├── data/
│   └── pdfs/                  # Legal document repository
│       ├── الدستور المصري المعدل 2019.pdf
│       ├── المدني.pdf
│       └── قانون_الاجراءات_الجنائية.pdf
│
├── chroma_db/                 # Vector database (auto-generated)
├── .env                       # Environment variables & API keys
├── requirements.txt           # Python dependencies
└── README.md                  # Project documentation
```

---

## 🚀 Installation & Setup

### Prerequisites

Before installing the Egyptian Smart Legal Advisor, ensure you have:

- **Python 3.10 or higher**
- **pip** (Python package manager)
- API keys from the following providers:
  - [Groq API Key](https://console.groq.com/keys) — For LLM inference
  - [Cohere API Key](https://dashboard.cohere.com/api-keys) — For embeddings and re-ranking

### Installation Steps

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd Legal-Assistant
```

#### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 3. Configure Environment Variables

Create a `.env` file in the project root directory with your API keys:

```env
GROQ_API_KEY=your_groq_api_key_here
COHERE_API_KEY=your_cohere_api_key_here
```

**Security Note:** Never commit the `.env` file to version control. It's already included in `.gitignore`.

#### 4. Launch the Application

```bash
uvicorn backend.main:app --reload
```

The application will be accessible at: **http://localhost:8000**

---

## 🔄 First Run vs Subsequent Runs

### Initial Startup

On the first application launch, the system performs a one-time initialization process:

1. **PDF Processing** — Reads all legal PDF documents from `data/pdfs/`
2. **Text Chunking** — Splits documents into optimized chunks (800 tokens with 150-token overlap)
3. **Embedding Generation** — Creates vector embeddings using Cohere's multilingual model
4. **Database Creation** — Stores embeddings in ChromaDB and persists to `chroma_db/` directory

**⏱️ Initialization Time:** This process occurs only once and typically takes 3-5 minutes depending on document size and API response times.

### Subsequent Launches

After the initial setup:

- ✅ Vector database loads directly from disk
- ✅ No PDF reprocessing required
- ✅ Application starts in seconds
- ✅ Immediate query readiness

**Performance Note:** The persistent ChromaDB ensures fast startup times for all subsequent runs.

---

## 📚 Adding New Legal Documents

To extend the system with additional legal documents:

### Step 1: Add PDF File

Place your new PDF document in the `data/pdfs/` directory.

### Step 2: Update Configuration

Edit `backend/config.py` and add the document to the `LEGAL_FILES` list:

```python
LEGAL_FILES = [
    ("الدستور المصري المعدل 2019.pdf", "الدستور المصري"),
    ("المدني.pdf", "القانون المدني"),
    ("قانون_الاجراءات_الجنائية.pdf", "الإجراءات الجنائية"),
    ("your_new_document.pdf", "Document Display Name"),  # Add your document here
]
```

**Configuration Format:**
- First parameter: PDF filename (must match the file in `data/pdfs/`)
- Second parameter: Display name for the document in the UI

### Step 3: Rebuild Vector Database

Delete the existing vector database to trigger a rebuild:

```bash
rm -rf chroma_db/
```

### Step 4: Restart Application

```bash
uvicorn backend.main:app --reload
```

The system will automatically process the new document and rebuild the vector database during startup.

---

## 🎨 User Interface Features

### Design Philosophy

The application features a professional legal-themed interface with:

- **Full Arabic RTL Support** — Right-to-left layout with proper Arabic typography
- **Professional Legal Aesthetic** — Navy blue and gold color scheme conveying authority and trust
- **Responsive Design** — Optimized for desktop, tablet, and mobile devices
- **Accessibility** — WCAG-compliant contrast ratios and semantic HTML

### Core Features

#### Real-Time Streaming Responses
Answers are generated and displayed token-by-token as they stream from the LLM, providing immediate feedback and natural reading experience.

#### Source Attribution
Every answer includes references to the specific legal documents and sections used, ensuring transparency and verifiability.

#### Quick-Start Examples
Pre-configured sample questions help users understand the system's capabilities and get started quickly.

#### Conversation Management
Clear conversation history with a one-click reset button to start fresh queries.

### Sidebar Components

The sidebar provides comprehensive system information:

- **System Status** — Real-time indicator (Ready / Loading)
- **Legal Sources** — List of loaded documents with status indicators
- **Database Metrics** — Total chunks indexed and retrieval statistics
- **AI Models** — Information about embedding, re-ranking, and generation models
- **Sample Questions** — Click-to-use examples for common legal queries

---

## 🔧 Configuration

All system parameters can be customized in `backend/config.py`:

### Model Configuration

```python
# Language Models
GROQ_MODEL = "llama-3.3-70b-versatile"           # LLM for answer generation
COHERE_EMBED_MODEL = "embed-multilingual-v3.0"   # Embedding model
COHERE_RERANK_MODEL = "rerank-multilingual-v3.0" # Re-ranking model
```

### Retrieval Parameters

```python
# Document Processing
CHUNK_SIZE = 800          # Characters per document chunk
CHUNK_OVERLAP = 150       # Overlap between consecutive chunks

# Retrieval Configuration
TOP_K_RETRIEVE = 10       # Initial documents retrieved from ChromaDB
TOP_N_RERANK = 4          # Documents after re-ranking (sent to LLM)
```

### Generation Parameters

```python
# LLM Settings
TEMPERATURE = 0.2         # Lower = more focused, Higher = more creative
MAX_TOKENS = 2048         # Maximum response length
```

**Tuning Guidelines:**
- Increase `CHUNK_SIZE` for documents with long, contextual passages
- Increase `TOP_K_RETRIEVE` if answers lack relevant context
- Increase `TOP_N_RERANK` for more comprehensive answers (higher latency)
- Adjust `TEMPERATURE` (0.0-1.0) to balance precision and creativity

---

## 📡 API Reference

### `GET /api/status`

Returns current system status and configuration information.

**Response Example:**
```json
{
  "ready": true,
  "vectordb_status": "loaded_from_disk",
  "embed_model": "embed-multilingual-v3.0",
  "rerank_model": "rerank-multilingual-v3.0",
  "llm_model": "llama-3.3-70b-versatile",
  "total_chunks": 870
}
```

**Response Fields:**
- `ready` — Whether the system is ready to process queries
- `vectordb_status` — Database initialization status
- `embed_model` — Embedding model identifier
- `rerank_model` — Re-ranking model identifier
- `llm_model` — Language model identifier
- `total_chunks` — Number of document chunks indexed

---

### `GET /api/sources`

Returns a list of all legal documents loaded into the system.

**Response Example:**
```json
[
  {
    "name": "الدستور المصري",
    "filename": "الدستور المصري المعدل 2019.pdf",
    "loaded": true
  },
  {
    "name": "القانون المدني",
    "filename": "المدني.pdf",
    "loaded": true
  }
]
```

**Response Fields:**
- `name` — Display name of the legal document
- `filename` — PDF filename
- `loaded` — Loading status

---

### `POST /api/ask`

Processes a legal question and returns a streaming response with answer and sources.

**Request Body:**
```json
{
  "question": "ما هي حقوق المتهم في الإجراءات الجنائية؟"
}
```

**Response Format:** Server-Sent Events (SSE)

The endpoint streams data in the following format:

```
data: {"type": "token", "content": "بناءً"}
data: {"type": "token", "content": " على"}
data: {"type": "token", "content": " قانون"}
...
data: {"type": "sources", "content": [{"source": "...", "content": "..."}]}
data: {"type": "time", "content": "2.34s"}
data: [DONE]
```

**Event Types:**
- `token` — Individual LLM output tokens (streamed in real-time)
- `sources` — Array of source documents with content excerpts
- `time` — Total processing time in seconds
- `[DONE]` — End-of-stream signal

**Error Responses:**
- `400 Bad Request` — Invalid or missing question parameter
- `500 Internal Server Error` — Processing error (see error message in response)

---

## 🛠️ Technology Stack

### Backend Technologies

| Technology | Purpose | Version/Model |
|-----------|---------|---------------|
| **FastAPI** | Modern, high-performance web framework | Latest |
| **LangChain** | LLM application orchestration framework | Latest |
| **Cohere** | Multilingual embeddings and re-ranking | embed-v3.0 / rerank-v3.0 |
| **Groq** | Fast LLM inference platform | LLaMA 3.3 70B |
| **ChromaDB** | Vector database for semantic search | Latest |
| **pdfplumber** | PDF text extraction and parsing | Latest |
| **arabic-reshaper** | Arabic text normalization | Latest |
| **python-bidi** | Bidirectional text processing | Latest |

### Frontend Technologies

| Technology | Purpose |
|-----------|---------|
| **HTML5** | Semantic markup and structure |
| **CSS3** | Modern styling with custom properties and flexbox/grid |
| **Vanilla JavaScript** | Pure JS implementation (no frameworks) |
| **Google Fonts** | Cairo (Arabic) and Inter (Latin) typefaces |
| **Server-Sent Events** | Real-time streaming communication |

### Key Features

✅ **Zero frontend dependencies** — No build process or npm packages required  
✅ **Async-first architecture** — Non-blocking I/O for optimal performance  
✅ **Streaming responses** — Token-by-token answer generation  
✅ **Multilingual support** — Native Arabic language processing  
✅ **Production-ready** — CORS, error handling, and input validation

---

## 🔒 Security Considerations

### API Key Management
- API keys stored securely in `.env` file
- `.env` excluded from version control via `.gitignore`
- Environment variables loaded at runtime only
- No hardcoded credentials in source code

### Application Security
- **CORS Configuration** — Enabled for local development with configurable origins
- **Input Validation** — Request validation using Pydantic models on backend
- **Sanitization** — Frontend input sanitization before submission
- **Error Handling** — Graceful error handling with user-friendly messages (no stack traces exposed)

### Data Privacy
- All processing occurs server-side
- No user queries stored or logged by default
- PDF documents remain local to the deployment
- API calls to Cohere and Groq follow their respective privacy policies

### Best Practices
- Keep dependencies updated regularly
- Review ChromaDB permissions in production deployments
- Use HTTPS in production environments
- Implement rate limiting for public deployments
- Consider authentication for production use cases

---

## 📝 License & Disclaimer

### License

This project is intended for **educational and research purposes**. 

### Legal Disclaimer

⚠️ **Important Notice:**

- This system is an **AI-powered research tool** and should not be considered a substitute for professional legal advice
- Legal interpretations provided are based on the documents loaded into the system and may not reflect the most current laws or amendments
- Always consult with a qualified legal professional for official legal guidance
- The developers assume no liability for decisions made based on information provided by this system
- This tool is designed to assist with legal research and understanding, not to provide definitive legal opinions

### Document Sources

Legal documents used in this system should be obtained from official governmental sources. Users are responsible for ensuring the accuracy and currency of documents added to the system.

---

## 👥 Contributing

Contributions to improve the Egyptian Smart Legal Advisor are welcome and appreciated!

### How to Contribute

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/improvement`)
3. **Commit your changes** (`git commit -m 'Add new feature'`)
4. **Push to the branch** (`git push origin feature/improvement`)
5. **Open a Pull Request**

### Contribution Guidelines

- Follow existing code style and conventions
- Add comments for complex logic
- Update documentation for new features
- Test changes thoroughly before submitting
- Ensure Arabic text handling is preserved

### Areas for Contribution

- Additional legal document processing
- UI/UX improvements
- Performance optimizations
- Multi-language interface support
- Enhanced error handling
- Additional API endpoints
- Documentation improvements

---

## 📧 Support & Contact

### Getting Help

If you encounter issues or have questions:

1. **Check the Documentation** — Review this README for setup and configuration guidance
2. **Search Existing Issues** — See if your question has been addressed
3. **Open a New Issue** — Provide detailed information about your problem:
   - System environment (OS, Python version)
   - Error messages or logs
   - Steps to reproduce the issue
   - Expected vs actual behavior

### Issue Reporting

When reporting bugs, please include:
- Python version and operating system
- Relevant error messages or stack traces
- Configuration details (without exposing API keys)
- Steps to reproduce the issue

### Feature Requests

Feature suggestions are welcome! Please provide:
- Clear description of the proposed feature
- Use case and benefits
- Any implementation ideas or considerations

---

## 👤 Author

**Zeyad Ahmed**

- 📧 Email: [ziada00700@gmail.com](mailto:ziada00700@gmail.com)
- 💼 LinkedIn: [linkedin.com/in/zeyad-ahmed-ab9595250](https://linkedin.com/in/zeyad-ahmed-ab9595250)
- 📱 Phone: +20 1200249877

Feel free to reach out for questions, collaboration opportunities, or feedback about the project!

---

## 🙏 Acknowledgments

This project leverages outstanding technologies and resources from the AI and legal communities:

### Technologies
- **[Cohere](https://cohere.com/)** — For state-of-the-art multilingual embeddings and re-ranking capabilities
- **[Groq](https://groq.com/)** — For providing ultra-fast LLM inference infrastructure
- **[LangChain](https://www.langchain.com/)** — For the comprehensive LLM application framework
- **[ChromaDB](https://www.trychroma.com/)** — For the efficient open-source vector database
- **[FastAPI](https://fastapi.tiangolo.com/)** — For the modern, high-performance web framework

### Legal Resources
- Egyptian legal texts sourced from official governmental repositories
- Document compilation adheres to public accessibility guidelines

### Community
- Open-source contributors and maintainers of the libraries used in this project
- The Egyptian legal and technology communities for feedback and support

---

<div align="center">

**Built with ❤️ for the Egyptian Legal Community**

*Empowering legal research through artificial intelligence*

</div>
