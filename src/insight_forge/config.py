from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field
import os
from typing import Optional

class LLMSettings(BaseSettings):
    """Settings specific to the LLM configurations."""
    reasoning_model: str = Field(default="gemini-3.1-flash-lite", description="The frontier model used for reasoning.")
    routing_model: str = Field(default="gemini-3.1-flash-lite", description="The smaller model used for fast routing or summarization.")
    critic_model: str = Field(default="gemini-3.1-flash-lite", description="A rigorous model specifically tuned or assigned for the Critic reflection loop.")

class AppSettings(BaseSettings):
    """Global Application Settings."""
    
    # Environment mode (e.g., local, dev, uat, prod)
    app_env: str = Field(default="local")
    
    # Global API Keys
    google_api_key: Optional[str] = Field(default=None)
    
    # Sub-module settings
    llm: LLMSettings = LLMSettings()

    # The config dict allows overriding with .env files
    # We dynamically load the .env file based on the APP_ENV environment variable
    model_config = SettingsConfigDict(
        env_file=f".env.{os.getenv('APP_ENV', 'local')}",
        env_file_encoding="utf-8",
        extra="ignore",
        env_nested_delimiter="__" # Allows overriding nested settings like LLM__REASONING_MODEL="gpt-4"
    )

# Instantiate a global singleton settings object
settings = AppSettings()
