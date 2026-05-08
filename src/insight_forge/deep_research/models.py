from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from insight_forge.config import settings

def get_reasoning_model() -> BaseChatModel:
    """
    Returns the reasoning model (e.g., Gemini 1.5 Pro).
    This function acts as a factory to ensure we can swap models based on configuration later.
    """
    model_name = settings.llm.reasoning_model
    return ChatGoogleGenerativeAI(model=model_name, temperature=0.2)

def get_routing_model() -> BaseChatModel:
    """
    Returns the routing/summarization model (e.g., Gemini 1.5 Flash).
    """
    model_name = settings.llm.routing_model
    return ChatGoogleGenerativeAI(model=model_name, temperature=0.1)

def get_critic_model() -> BaseChatModel:
    """
    Returns a model assigned for adversarial critique.
    A temperature of 0.0 is often preferred for strict adherence to formatting and criteria.
    """
    model_name = settings.llm.critic_model
    return ChatGoogleGenerativeAI(model=model_name, temperature=0.0)
