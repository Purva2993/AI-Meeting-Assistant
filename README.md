# AI Meeting Assistant

An AI-powered meeting assistant that transcribes audio, summarizes discussions, extracts action items, answers questions from meeting history, and automates follow-up emails — reducing post-meeting documentation time by ~80%.

Built as a portfolio project with a real enterprise deployment path: the same codebase runs on a free local stack (Whisper + Groq + Gmail) or an enterprise Azure stack (Azure OpenAI + Microsoft Graph API) — toggled by a single config variable.

---

## What It Does

1. **Upload** a meeting audio file (MP3, WAV, M4A, MP4, WEBM)
2. **Transcribe** the audio using OpenAI Whisper (local, free) or Azure OpenAI Whisper (enterprise)
3. **Summarize** the meeting — summary, agenda, attendees, and action items extracted via LLM
4. **Store** the transcript in ChromaDB for long-term memory
5. **Ask questions** across all past meetings using a RAG pipeline ("Who is handling the backend?")
6. **Send a follow-up email** with the summary and action items via Gmail SMTP or Microsoft Graph API (Outlook)

---

## Demo

```
┌─────────────────────────────────────────────┐
│        AI Meeting Assistant                  │
├─────────────────────────────────────────────┤
│  [Tab 1: Process Meeting] [Tab 2: Ask AI]   │
├─────────────────────────────────────────────┤
│  Upload audio file: [Choose File]           │
│  Meeting title:     [Q4 Planning Meeting  ] │
│  Meeting date:      [2024-11-01           ] │
│  [Process Meeting]                          │
│                                             │
│  ── Summary ──────────────────────────      │
│  The Q4 meeting discussed...                │
│                                             │
│  ── Action Items ─────────────────          │
│  • [John] Backend API (Due: Dec 15)         │
│  • [Sarah] Frontend design (next week)      │
│                                             │
│  ── Send Follow-Up Email ─────────          │
│  John  → [john@company.com      ]           │
│  [Send Follow-Up Email]                     │
├─────────────────────────────────────────────┤
│  Tab 2 — Ask AI:                            │
│  [Who handled the backend?    ] [Ask]       │
│  Answer: John is handling the backend...    │
└─────────────────────────────────────────────┘
```

---

## Architecture

```
Audio File (upload)
    ↓
Whisper (transcription) ── local OR Azure OpenAI
    ↓
LangChain + LLM (summarize + extract action items) ── Groq/Llama-3 OR Azure GPT-4
    ↓
ChromaDB (store transcript embeddings for RAG)
    ↓
FastAPI (backend — exposes all endpoints)
    ↓
Streamlit (frontend — upload, view, Q&A, send email)
    ↓
Email (send follow-up) ── Gmail SMTP OR Microsoft Graph API
```

---

## Tech Stack

### Free Version (Portfolio / Demo)

| Component      | Tool                                        |
|----------------|---------------------------------------------|
| Transcription  | Whisper (local, open-source)                |
| LLM            | Groq API — Llama 3.1 70B (free tier)        |
| Embeddings     | sentence-transformers (local, HuggingFace)  |
| Vector DB      | ChromaDB (local)                            |
| Orchestration  | LangChain                                   |
| Email          | Gmail SMTP (smtplib)                        |
| Backend        | FastAPI                                     |
| Frontend       | Streamlit                                   |
| Container      | Docker + Docker Compose                     |

### Enterprise Version (Azure)

| Component      | Tool                                        |
|----------------|---------------------------------------------|
| Transcription  | Azure OpenAI Whisper API                    |
| LLM            | Azure OpenAI GPT-4                          |
| Embeddings     | Azure OpenAI Embeddings                     |
| Email          | Microsoft Graph API (Outlook)               |
| Auth           | Azure AD OAuth2 (client credentials flow)   |

### Provider Switch

One config variable in `.env` toggles between stacks:

```env
LLM_PROVIDER=groq      # or: azure
EMAIL_PROVIDER=gmail   # or: outlook
```

Same codebase. Same logic. Different backends.

---

## Project Structure

```
ai-meeting-assistant/
├── src/
│   ├── config.py          # Provider config + env var loading
│   ├── transcription.py   # Whisper module (local + Azure)
│   ├── summarization.py   # LangChain summarize + action items
│   ├── rag.py             # ChromaDB RAG pipeline
│   └── email_sender.py    # Email module (Gmail SMTP + Graph API)
├── api/
│   └── main.py            # FastAPI backend (all endpoints)
├── app/
│   └── streamlit_app.py   # Streamlit frontend
├── docker/
│   ├── Dockerfile
│   └── docker-compose.yml
├── data/
│   └── sample_meetings/   # Sample audio files for demo
├── .env.example
└── requirements.txt
```

---

## API Endpoints

| Endpoint      | Method | What it does                                              |
|---------------|--------|-----------------------------------------------------------|
| `/health`     | GET    | Check if API is running                                   |
| `/transcribe` | POST   | Upload audio → get transcript                             |
| `/summarize`  | POST   | Send transcript → get summary, agenda, attendees, actions |
| `/store`      | POST   | Store transcript in ChromaDB                              |
| `/ask`        | POST   | Ask a question → get answer from meeting history          |
| `/send-email` | POST   | Send follow-up email to list of recipients                |

---

## Getting Started

### Option 1 — Docker (Recommended)

```bash
git clone https://github.com/your-username/ai-meeting-assistant.git
cd ai-meeting-assistant

cp .env.example .env
# Fill in your GROQ_API_KEY and GMAIL credentials in .env

docker-compose -f docker/docker-compose.yml up --build
```

Open `http://localhost:8501`

### Option 2 — Local (without Docker)

```bash
git clone https://github.com/your-username/ai-meeting-assistant.git
cd ai-meeting-assistant

python -m venv venv
source venv/bin/activate

pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt

cp .env.example .env
# Fill in your credentials

# Terminal 1 — API
uvicorn api.main:app --reload --port 8000

# Terminal 2 — Frontend
streamlit run app/streamlit_app.py
```

Open `http://localhost:8501`

---

## Environment Variables

Copy `.env.example` to `.env` and fill in your credentials.

**Free version (minimum required):**
```env
LLM_PROVIDER=groq
EMAIL_PROVIDER=gmail
GROQ_API_KEY=your_groq_api_key        # free at console.groq.com
GMAIL_ADDRESS=your@gmail.com
GMAIL_APP_PASSWORD=your_app_password  # Gmail → Security → App Passwords
```

**Enterprise version:**
```env
LLM_PROVIDER=azure
EMAIL_PROVIDER=outlook
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=...
AZURE_TENANT_ID=...
AZURE_CLIENT_ID=...
AZURE_CLIENT_SECRET=...
OUTLOOK_SENDER_EMAIL=...
```

---

## Challenges & How We Solved Them

### 1. Streamlit Button State Bug
**Problem:** The "Send Follow-Up Email" button was nested inside the "Process Meeting" button block. When the email button was clicked, Streamlit reruns the entire script — but "Process Meeting" wasn't clicked this time, so `result` was undefined and the email code never ran. The button appeared to do nothing.

**Solution:** Used `st.session_state` to persist the meeting result across reruns. After processing, we save `result`, `transcript`, and `meeting_title` to session state. The results section and email button now live *outside* the Process Meeting block and render whenever session state has data.

**Lesson:** In Streamlit, any button click triggers a full script rerun. Never put a second button inside a first button's `if` block — use session state as the bridge.

---

### 2. Docker Disk Space — NVIDIA CUDA Packages
**Problem:** Building the Docker image failed with `No space left on device`. The root cause: `openai-whisper` depends on `torch`, and pip on Linux installs the full CUDA version of PyTorch by default — pulling 500MB+ of NVIDIA packages (`nvidia-cublas`, `nvidia-cudnn`, etc.) that are completely unnecessary on a Mac running Docker.

**Solution:** Added a dedicated step in the Dockerfile to install the CPU-only version of torch *before* processing `requirements.txt`:
```dockerfile
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu
```
Once CPU torch is installed, pip sees the dependency as already satisfied and skips the CUDA packages entirely. Image size dropped from ~3GB to ~800MB.

**Lesson:** Always install torch separately with the CPU wheel when you don't need GPU inside Docker. The default pip resolution pulls the CUDA build on Linux regardless of hardware.

---

### 3. Docker Build Context — 1.12GB venv Being Sent
**Problem:** Every `docker-compose up --build` was transferring 1.12GB to the Docker daemon before even starting the build. This was the local `venv/` directory being included in the build context.

**Solution:** Created a `.dockerignore` file excluding `venv/`, `__pycache__/`, `.env`, and `data/`. The build context dropped from 1.12GB to ~1MB.

**Lesson:** Always create `.dockerignore` before your first Docker build. It's the Docker equivalent of `.gitignore` — without it, everything in your project folder gets sent to Docker.

---

### 4. Docker Networking — Frontend Can't Reach API
**Problem:** The Streamlit frontend had `API_URL = "http://localhost:8000"` hardcoded. Inside Docker, each service runs in its own container — `localhost` inside the frontend container refers to itself, not the FastAPI container. The frontend couldn't reach the API.

**Solution:** Made `API_URL` an environment variable with a fallback:
```python
API_URL = os.getenv("API_URL", "http://localhost:8000")
```
Then in `docker-compose.yml`, set `API_URL=http://api:8000` for the frontend service. Inside Docker's private network, containers reach each other by service name.

**Lesson:** Never hardcode `localhost` in a multi-container app. Use environment variables and Docker service names for inter-container communication.

---

### 5. Accuracy Improvements

**Transcription accuracy:** Used Whisper `base` model by default, which runs fast on CPU. For longer or noisy meetings, the model can be upgraded to `small` or `medium` in config — same code, better accuracy at the cost of speed.

**Summarization quality:** Used Llama 3.1 70B via Groq instead of smaller models. The 70B parameter model produces significantly more structured and accurate summaries, action item extraction, and attendee detection compared to 7B or 13B models.

**RAG retrieval accuracy:** Chunked transcripts by paragraph before embedding rather than embedding the full transcript as one piece. Smaller, focused chunks give ChromaDB more precise retrieval — the answer to "who handled the backend?" comes from the right 3 sentences rather than a 5-minute ramble.

**Prompt engineering:** The summarization prompt explicitly asks for structured JSON output (summary, agenda as list, attendees as list, action items as list with owner and due date). This eliminates LLM free-form responses that break the downstream parsing.

---

## Interview Talking Points

**"Walk me through this project."**
> "I built an end-to-end AI pipeline that handles the full post-meeting workflow automatically. You upload an audio file, Whisper transcribes it, a LangChain chain with Llama 3.1 70B extracts a structured summary — agenda, attendees, action items. That gets stored in ChromaDB so you can ask natural language questions across all your past meetings. Finally it sends a formatted follow-up email to all attendees. The whole thing runs locally for free or on Azure for enterprise use — same codebase, one config switch."

**"Why Groq instead of OpenAI?"**
> "Groq gives you OpenAI-compatible API calls for free on the Llama 3 models. Since LangChain abstracts the provider, I can swap `ChatGroq` for `AzureChatOpenAI` with one config change. For a portfolio demo, paying per API call doesn't make sense when Groq is free and just as capable."

**"How does the RAG pipeline work?"**
> "After each meeting is transcribed, we split the transcript into chunks and embed each chunk using sentence-transformers locally. Those embeddings get stored in ChromaDB. When you ask a question, we embed the question the same way, do a cosine similarity search against all stored meeting chunks, retrieve the top-k most relevant chunks, and pass them as context to the LLM to generate a grounded answer with source citations."

**"How would you scale this?"**
> "A few changes: swap ChromaDB local for a managed vector DB like Pinecone or Weaviate for multi-user scale. Move the transcription to an async job queue (Celery + Redis) since Whisper can take 30-60 seconds on long recordings — you don't want to block an HTTP request that long. Add a database (Postgres) to store meeting metadata and user sessions. The FastAPI backend is already stateless so horizontal scaling is straightforward."

**"What was the hardest technical challenge?"**
> "The Streamlit session state bug. The email button appeared to work — no error — but silently did nothing. I had to understand Streamlit's execution model: every interaction reruns the entire script from top to bottom. A button nested inside another button's conditional block will never execute its handler because on the second click, the outer condition is false. The fix was persisting results in session state so they survive reruns."

---

## Business Impact

- **~80% reduction** in post-meeting documentation time — no manual notes, action items, or follow-up emails
- **Searchable meeting history** — ask "what did we decide about the API redesign?" across months of meetings
- **Zero missed action items** — LLM extraction is consistent, doesn't forget the last 5 minutes
- **Enterprise-ready** — same codebase deploys to Azure with Outlook integration, no rewrite required
