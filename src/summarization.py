from langchain_groq import ChatGroq
from langchain_openai import AzureChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from src.config import get_settings
settings = get_settings()

SUMMARY_PROMPT = ChatPromptTemplate.from_template("""
  You are an expert meeting assistant. Analyze the meeting transcript below and provide exactly these four sections in this exact order:

  1. SUMMARY
  A concise 3-5 sentence summary of what was discussed.

  2. AGENDA
  List only the topics and subjects discussed (NOT names of people):
  - Topic 1
  - Topic 2

  3. ATTENDEES
  List only the names of people mentioned or present in the meeting (NOT topics):
  - Name 1
  - Name 2

  4. ACTION ITEMS
  List every action item in this exact format:
  - [OWNER] Task description (Due: deadline if mentioned, otherwise "Not specified")

  Important: AGENDA = topics only. ATTENDEES = people's names only. Keep them separate.

  TRANSCRIPT:
  {transcript}
  """)

def get_llm():
      if settings.llm_provider == "groq":
          return ChatGroq(
              api_key=settings.groq_api_key,
              model=settings.groq_model
          )
      elif settings.llm_provider == "azure":
          return AzureChatOpenAI(
              api_key=settings.azure_openai_api_key,
              azure_endpoint=settings.azure_openai_endpoint,
              azure_deployment=settings.azure_openai_deployment_name,
              api_version=settings.azure_openai_api_version
          )
      else:
          raise ValueError(f"Unknown LLM provider: {settings.llm_provider}")
      
def _parse_output(raw_output: str) -> tuple:
    summary = ""
    agenda = []
    attendees = []
    action_items = []
    lines = raw_output.strip().split("\n")
    section = None

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if "SUMMARY" in line.upper():
            section = "summary"
            continue
        if "AGENDA" in line.upper():
            section = "agenda"
            continue
        if "ATTENDEES" in line.upper():
            section = "attendees"
            continue
        if "ACTION ITEMS" in line.upper():
            section = "actions"
            continue
        # Strip leading bullet or dash if present
        clean = line.lstrip("-•").strip()
        if section == "summary":
            summary += clean + " "
        elif section == "agenda":
            agenda.append(clean)
        elif section == "attendees":
            attendees.append(clean)
        elif section == "actions":
            action_items.append(clean)
    return summary.strip(), agenda, attendees, action_items
  

def summarize(transcript: str) -> dict:
      llm = get_llm()
      chain = SUMMARY_PROMPT | llm | StrOutputParser()
      raw_output = chain.invoke({"transcript": transcript})

      summary, agenda, attendees, action_items = _parse_output(raw_output)
  
      return {
          "summary": summary,
          "agenda": agenda,
          "attendees": attendees,
          "action_items": action_items,
          "raw": raw_output
      }

'''

  # What Each Part Does
  
  SUMMARY_PROMPT — the instruction we send to the LLM. We tell it exactly what format to use so _parse_output() can reliably split the response into summary and action items. Structured prompts give structured outputs.

  get_llm() — returns either a Groq or Azure LLM client based on the config. LangChain wraps both in the same interface — so chain.invoke() works identically regardless of provider.

  chain = SUMMARY_PROMPT | llm | StrOutputParser() — this is LangChain's pipe syntax. It means: fill the prompt → send to LLM → parse response as string. Clean and readable.

  summarize() — the public function. Returns a dict with summary, action_items (a list), and raw (full LLM output in case you need it).

  _parse_output() — splits the LLM response by section headers. Looks for "SUMMARY" and "ACTION ITEMS" headings, then collects lines under each.
  
  '''