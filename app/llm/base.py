from abc import ABC, abstractmethod

from langchain_core.language_models import BaseChatModel


class LLMBackend(ABC):
    """
    Strategy interface for LLM backends.
    Allows swapping Ollama ↔ OpenAI without changing any agent code.
    """

    @abstractmethod
    def get_model(self) -> BaseChatModel:
        """Return a configured LangChain chat model."""
        ...

    @property
    @abstractmethod
    def model_name(self) -> str:
        """Human-readable model identifier."""
        ...
