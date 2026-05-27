'''
This is the web UI. Everything we built so far gets presented here in a clean interface.

  Here's what the UI will look like:

  ┌─────────────────────────────────────────────┐
  │        AI Meeting Assistant                  │
  ├─────────────────────────────────────────────┤
  │  [Tab 1: Process Meeting] [Tab 2: Ask AI]   │
  ├─────────────────────────────────────────────┤
  │                                             │
  │  Tab 1:                                     │
  │  Upload audio file: [Choose File]           │
  │  Meeting title:     [____________]          │
  │  Meeting date:      [____________]          │
  │                                             │
  │  [Process Meeting]                          │
  │                                             │
  │  ── Summary ──────────────────────────      │
  │  The Q4 meeting discussed...                │
  │                                             │
  │  ── Agenda ───────────────────────          │
  │  • Backend API integration                  │
  │  • Frontend dashboard design                │
  │                                             │
  │  ── Attendees & Send Email ───────          │
  │  John  → [john@company.com      ]           │
  │  Sarah → [sarah@company.com     ]           │
  │  [Send Follow-Up Email]                     │
  │                                             │
  │  ── Action Items ─────────────────          │
  │  • [John] Backend API (Due: Dec 15)         │
  │  • [Sarah] Frontend design (Due: next week) │
  │                                             │
  ├─────────────────────────────────────────────┤
  │  Tab 2:                                     │
  │  Ask anything about past meetings:          │
  │  [Who handled the backend?    ] [Ask]       │
  │                                             │
  │  Answer: John is handling the backend...    │
  │  Sources: meeting_001                       │
  └─────────────────────────────────────────────┘

'''
import os
import streamlit as st
import requests
API_URL = os.getenv("API_URL","http://localhost:8000")
st.set_page_config(
    page_title="AI Meeting Assistant",
    page_icon="🎙️  ",
    layout="wide"
)

st.title("AI Meeting Assistant")
st.caption("Transcribe, summarize, and query your meetings using AI")
tab1, tab2 = st.tabs(["Process Meeting", "Ask AI"])
# Persist meeting results across Streamlit reruns
if "meeting_result" not in st.session_state:
    st.session_state.meeting_result = None
if "transcript" not in st.session_state:
    st.session_state.transcript = None
if "meeting_title" not in st.session_state:
    st.session_state.meeting_title = ""
# ── Tab 1: Process Meeting ───────────────────────────────────────
with tab1:

    col1, col2 = st.columns(2)
    with col1:
        meeting_title = st.text_input("Meeting Title", placeholder="Q4 Planning Meeting")
    with col2:
        meeting_date = st.text_input("Meeting Date", placeholder="2024-11-01")
    audio_file = st.file_uploader(
        "Upload Meeting Audio",
        type=["mp3", "wav", "m4a", "mp4", "webm"]
    )
    if st.button("Process Meeting", type="primary", disabled=not audio_file):
        with st.spinner("Transcribing audio..."):
            response = requests.post(
                f"{API_URL}/transcribe",
                files={"file": (audio_file.name, audio_file.getvalue(), audio_file.type)}
            )
            transcript = response.json()["transcript"]
        with st.spinner("Summarizing..."):
            response = requests.post(
                f"{API_URL}/summarize",
                json={"transcript": transcript}
            )
            result = response.json()
        meeting_id = meeting_title.replace(" ", "_").lower() or "meeting"
        with st.spinner("Storing in memory..."):
            requests.post(
                f"{API_URL}/store",
                json={
                    "meeting_id": meeting_id,
                    "transcript": transcript,
                    "title": meeting_title,
                    "date": meeting_date
                }
            )
        # Save to session state so results survive the rerun triggered by email button
        st.session_state.meeting_result = result
        st.session_state.transcript = transcript
        st.session_state.meeting_title = meeting_title
        st.success("Meeting processed successfully!")
    # ── Show results + email section whenever a result exists ────
    if st.session_state.meeting_result:
        result = st.session_state.meeting_result
        transcript = st.session_state.transcript
        meeting_title = st.session_state.meeting_title
        st.divider()
        # Summary
        st.subheader("Summary")
        st.write(result["summary"])
        # Agenda
        st.subheader("Agenda")
        for item in result["agenda"]:
            st.markdown(f"- {item}")
        # Action Items
        st.subheader("Action Items")
        for item in result["action_items"]:
            st.markdown(f"- {item}")
        # Attendees + Email
        st.divider()
        st.subheader("Send Follow-Up Email")
        st.caption("Attendees were auto-detected. Add their emails below.")
        attendee_emails = {}
        for name in result["attendees"]:
            email = st.text_input(f"{name}", placeholder=f"{name.lower()}@company.com", key=name)
            attendee_emails[name] = email
        extra = st.text_input("Add more recipients (comma separated)", placeholder="manager@company.com, hr@company.com")
        if st.button("Send Follow-Up Email"):
            to_emails = [e for e in attendee_emails.values() if e.strip()]
            if extra.strip():
                to_emails += [e.strip() for e in extra.split(",") if e.strip()]
            if not to_emails:
                st.warning("Please enter at least one email address.")
            else:
                with st.spinner("Sending email..."):
                    response = requests.post(
                        f"{API_URL}/send-email",
                        json={
                            "to_emails": to_emails,
                            "meeting_title": meeting_title,
                            "summary": result["summary"],
                            "agenda": result["agenda"],
                            "attendees": result["attendees"],
                            "action_items": result["action_items"]
                        }
                    )
                st.success(f"Email sent to: {', '.join(to_emails)}")
        # Full transcript
        with st.expander("View Full Transcript"):
            st.write(transcript)
# ── Tab 2: Ask AI ────────────────────────────────────────────────
with tab2:
    st.subheader("Ask Anything About Past Meetings")
    st.caption("Questions are answered from all meetings stored in memory.")
    question = st.text_input("Your question", placeholder="Who is handling the backend integration?")
    if st.button("Ask", type="primary", disabled=not question):
        with st.spinner("Searching meeting history..."):
            response = requests.post(
                f"{API_URL}/ask",
                json={"question": question}
            )
            result = response.json()
        st.markdown("**Answer:**")
        st.write(result["answer"])

        if result["sources"]:
            st.caption(f"Sources: {', '.join(result['sources'])}")


