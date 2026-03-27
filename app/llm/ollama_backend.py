from langchain_ollama import ChatOllama

from app.llm.base import LLMBackend


class OllamaBackend(LLMBackend):
    """LLM backend that uses a local Ollama instance."""

    def __init__(self, base_url: str, model: str) -> None:
        self._base_url = base_url
        self._model = model

    def get_model(self) -> ChatOllama:
        return ChatOllama(base_url=self._base_url, model=self._model, temperature=0)

    @property
    def model_name(self) -> str:
        return self._model
