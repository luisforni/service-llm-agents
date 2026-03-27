from app.core.config import settings
from app.llm.base import LLMBackend
from app.llm.ollama_backend import OllamaBackend
from app.llm.openai_backend import OpenAIBackend


class LLMProviderFactory:
    """
    Factory that creates the appropriate LLM backend from configuration.

    The decision point for Ollama vs OpenAI is centralised here.
    All agent code receives an LLMBackend — not a concrete class.
    """

    @staticmethod
    def create() -> LLMBackend:
        if settings.LLM_BACKEND == "openai":
            if not settings.OPENAI_API_KEY:
                raise ValueError("OPENAI_API_KEY must be set when LLM_BACKEND=openai")
            return OpenAIBackend(api_key=settings.OPENAI_API_KEY, model=settings.OPENAI_MODEL)
        return OllamaBackend(base_url=settings.OLLAMA_BASE_URL, model=settings.OLLAMA_MODEL)
