'''
    This is the memory of the meeting assistant. Every meeting transcript gets stored in ChromaDB as vector embeddings. Later, when you ask "What did John say about the backend?", it searches all past meetings by meaning — not just keywords.

  Transcript text
        ↓
  Split into chunks (sentences/paragraphs)
        ↓
  Convert each chunk to a vector embedding (sentence-transformers)
        ↓
  Store in ChromaDB on disk
        ↓
  Later: query → embed query → find similar chunks → return context

'''

import os
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from src.config import get_settings

from langchain_groq import ChatGroq
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
settings = get_settings()


embedding_fn = SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

def _get_collection():
    client = chromadb.PersistentClient(path=settings.chroma_persist_dir)
    return client.get_or_create_collection(
        name="meetings",
        embedding_function=embedding_fn
    )

def store_meeting(meeting_id: str, transcript: str, metadata: dict = {}):
    collection = _get_collection()

    chunks = _chunk_text(transcript)
    ids = [f"{meeting_id}chunk{i}" for i in range(len(chunks))]
    metadatas = [{**metadata, "meeting_id": meeting_id, "chunk_index": i}
                 for i in range(len(chunks))]
    collection.add(
        documents=chunks,
        ids=ids,
        metadatas=metadatas
    )
    print(f"Stored {len(chunks)} chunks for meeting: {meeting_id}")
def query_meetings(question: str, n_results: int = 5) -> list[dict]:
    collection = _get_collection()

    results = collection.query(
        query_texts=[question],
        n_results=n_results
    )
    output = []
    for i, doc in enumerate(results["documents"][0]):
        output.append({
            "text": doc,
            "meeting_id": results["metadatas"][0][i].get("meeting_id"),
            "distance": results["distances"][0][i]
        })
    return output

def _chunk_text(text: str, chunk_size: int = 200) -> list[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i:i + chunk_size])
        chunks.append(chunk)
    return chunks


QA_PROMPT = ChatPromptTemplate.from_template("""
  You are a meeting assistant with access to past meeting transcripts.
  Answer the question using ONLY the context provided below.
  If the answer is not in the context, say "I could not find that information in the meeting records."

  CONTEXT FROM PAST MEETINGS:
  {context}

  QUESTION:
  {question}

  ANSWER:
  """)

def answer_question(question: str) -> dict:
      relevant_chunks = query_meetings(question, n_results=5)

      if not relevant_chunks:
          return {
              "answer": "No meetings found in the database.",
              "sources": []
          }

      context = "\n\n".join([
          f"[{c['meeting_id']}]: {c['text']}" for c in relevant_chunks
      ])

      if settings.llm_provider == "groq":
          llm = ChatGroq(
              api_key=settings.groq_api_key,
              model=settings.groq_model
          )
      else:
          llm = AzureChatOpenAI(
              api_key=settings.azure_openai_api_key,
              azure_endpoint=settings.azure_openai_endpoint,
              azure_deployment=settings.azure_openai_deployment_name,
              api_version=settings.azure_openai_api_version
          )

      chain = QA_PROMPT | llm | StrOutputParser()
      answer = chain.invoke({"context": context, "question": question})

      sources = list(set([c["meeting_id"] for c in relevant_chunks]))

      return {
          "answer": answer,
          "sources": sources
      }

'''

What Each Part Does

embedding_fn — loads all-MiniLM-L6-v2 from HuggingFace. This model converts text into a 384-dimensional vector. Similar meaning = similar vector. First run downloads ~80MB model weights.
_get_collection() — opens (or creates) a ChromaDB collection called meetings stored on disk at ./data/chroma_db. Persistent means it survives restarts — your meeting history is always there.
store_meeting() — takes a transcript, splits it into chunks, and stores each chunk with its embedding. meeting_id is a unique identifier (we'll use the filename or a timestamp later). metadata carries extra info like meeting date or title.
query_meetings() — takes a natural language question, embeds it, and finds the 5 most semantically similar chunks across ALL stored meetings. Returns the matching text plus which meeting it came from.
_chunk_text() — splits long transcripts into 200-word chunks. We chunk because embedding one massive transcript as a single vector loses detail — smaller chunks give more precise retrieval.

-------------------------------------------------------------------------------------

This is where RAG becomes powerful. The user asks a question → we retrieve relevant chunks from ChromaDB → we send those chunks + the question to the LLM → the LLM answers using only meeting context.

  User question
        ↓
  Embed question → search ChromaDB → retrieve top 5 matching chunks
        ↓
  Build prompt: "Using only this context, answer the question"
        ↓
  LLM generates answer grounded in real meeting content
        ↓
  Return answer to user

-------------------------------------------------------------------------------------
'''

