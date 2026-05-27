from groq import Groq
from openai import AzureOpenAI
from src.config import get_settings
settings = get_settings()
def transcribe(audio_path: str) -> str:
    if settings.llm_provider == "groq":
        return _transcribe_groq(audio_path)
    elif settings.llm_provider == "azure":
        return _transcribe_azure(audio_path)
    else:
        raise ValueError(f"Unknown LLM provider: {settings.llm_provider}")
def _transcribe_groq(audio_path: str) -> str:
    client = Groq(api_key=settings.groq_api_key)
    with open(audio_path, "rb") as audio_file:
        response = client.audio.transcriptions.create(
            model="whisper-large-v3-turbo",
            file=audio_file,
            response_format="text"
        )
    return response
def _transcribe_azure(audio_path: str) -> str:
    client = AzureOpenAI(
        api_key=settings.azure_openai_api_key,
        azure_endpoint=settings.azure_openai_endpoint,
        api_version=settings.azure_openai_api_version
    )
    with open(audio_path, "rb") as audio_file:
        response = client.audio.transcriptions.create(
            model=settings.azure_openai_whisper_deployment,
            file=audio_file,
            response_format="text"
        )
    return response