'''
 This is the FastAPI backend — it wires all the modules together and exposes them as HTTP endpoints. The Streamlit frontend will call these endpoints.

  Streamlit UI
       ↓
  HTTP requests
       ↓
  FastAPI (api/main.py)
       ↓
  Calls src/transcription.py, src/summarization.py, src/rag.py, src/email_sender.py

  Here are the endpoints we'll build:

  ┌─────────────┬────────┬────────────────────────────────────────────────────────────────┐
  │  Endpoint   │ Method │                          What it does                          │
  ├─────────────┼────────┼────────────────────────────────────────────────────────────────┤
  │ /transcribe │ POST   │ Upload audio → get transcript                                  │
  ├─────────────┼────────┼────────────────────────────────────────────────────────────────┤
  │ /summarize  │ POST   │ Send transcript → get summary, agenda, attendees, action items │
  ├─────────────┼────────┼────────────────────────────────────────────────────────────────┤
  │ /store      │ POST   │ Store transcript in ChromaDB                                   │
  ├─────────────┼────────┼────────────────────────────────────────────────────────────────┤
  │ /ask        │ POST   │ Ask a question → get answer from meeting history               │
  ├─────────────┼────────┼────────────────────────────────────────────────────────────────┤
  │ /send-email │ POST   │ Send follow-up email to list of recipients                     │
  ├─────────────┼────────┼────────────────────────────────────────────────────────────────┤
  │ /health     │ GET    │ Check if API is running                                        │
  └─────────────┴────────┴────────────────────────────────────────────────────────────────┘

'''

import os
import uuid
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.transcription import transcribe
from src.summarization import summarize
from src.rag import store_meeting, answer_question
from src.email_sender import send_follow_up_email
app = FastAPI(
    title="AI Meeting Assistant",
    description="Transcribe, summarize, and query your meetings using AI",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"]
)
# ── Request/Response Models ──────────────────────────────────────
class SummarizeRequest(BaseModel):
    transcript: str
class StoreRequest(BaseModel):
    meeting_id: str
    transcript: str
    title: str = ""
    date: str = ""
class AskRequest(BaseModel):
    question: str
class EmailRequest(BaseModel):
    to_emails: list[str]
    meeting_title: str
    summary: str
    agenda: list[str]
    attendees: list[str]
    action_items: list[str]
# ── Endpoints ────────────────────────────────────────────────────
@app.get("/health")
def health():
    return {"status": "ok"}
@app.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    allowed = {".mp3", ".wav", ".m4a", ".mp4", ".webm"}
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in allowed:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {ext}. Allowed: {allowed}"
        )
    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        tmp.write(await file.read())
        tmp_path = tmp.name
    try:
        transcript = transcribe(tmp_path)
    finally:
        os.remove(tmp_path)
    return {"transcript": transcript}
@app.post("/summarize")
def summarize_transcript(request: SummarizeRequest):
    result = summarize(request.transcript)
    return result
@app.post("/store")
def store_transcript(request: StoreRequest):
    store_meeting(
        meeting_id=request.meeting_id,
        transcript=request.transcript,
        metadata={"title": request.title, "date": request.date}
    )
    return {"message": f"Meeting {request.meeting_id} stored successfully"}
@app.post("/ask")
def ask_question(request: AskRequest):
    result = answer_question(request.question)
    return result
@app.post("/send-email")
def send_email(request: EmailRequest):
    summary_result = {
        "summary": request.summary,
        "agenda": request.agenda,
        "attendees": request.attendees,
        "action_items": request.action_items
    }
    send_follow_up_email(
        to_emails=request.to_emails,
        meeting_title=request.meeting_title,
        summary_result=summary_result
    )
    return {"message": f"Email sent to {request.to_emails}"}

'''

  What Each Part Does
  
  CORSMiddleware — allows the Streamlit frontend (running on port 8501) to call the FastAPI backend (running on port 8000) without browser security errors.

  Pydantic models (BaseModel) — define the exact shape of request bodies. FastAPI automatically validates incoming requests against these — if a required field is missing it returns a clear error.

  /transcribe — saves the uploaded audio to a temp file, runs Whisper on it, then deletes the temp file. The try/finally ensures the temp file is always cleaned up even if transcription fails.

  /store — stores the transcript in ChromaDB. Generates a unique meeting_id if not provided.

  /send-email — takes the structured summary fields separately (not the raw dict) because JSON APIs need explicit typed fields.

'''

'''
---------------------------------------------------------------------------------------
Start the API server:
  uvicorn api.main:app --reload --port 8000

  Then open a new terminal tab and test the health endpoint:
  curl http://localhost:8000/health
  
  You should see:
  {"status": "ok"}
  
  Also open http://localhost:8000/docs in your browser — FastAPI auto-generates a beautiful interactive API documentation page where you can test all endpoints.

  Share what you see and we move to the final step — Streamlit frontend.
---------------------------------------------------------------------------------------
'''