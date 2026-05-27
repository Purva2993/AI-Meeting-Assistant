from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):

      # Provider switches
      llm_provider: str = "groq"       # groq | azure
      email_provider: str = "gmail"    # gmail | outlook

      # Groq (free version)
      groq_api_key: str = ""
      groq_model: str = "llama-3.1-70b-versatile"

      # Gmail SMTP (free version)
      gmail_address: str = ""
      gmail_app_password: str = ""

      # Azure OpenAI (enterprise version)
      azure_openai_api_key: str = ""
      azure_openai_endpoint: str = ""
      azure_openai_deployment_name: str = "gpt-4"
      azure_openai_whisper_deployment: str = "whisper"
      azure_openai_embedding_deployment: str = "text-embedding-ada-002"
      azure_openai_api_version: str = "2024-02-01"

      # Microsoft Graph API (enterprise version)
      azure_tenant_id: str = ""
      azure_client_id: str = ""
      azure_client_secret: str = ""
      outlook_sender_email: str = ""

      # ChromaDB
      chroma_persist_dir: str = "./data/chroma_db"
  
      class Config:
          env_file = ".env"
          env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
      return Settings()