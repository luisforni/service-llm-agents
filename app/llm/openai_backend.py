from langchain_openai import ChatOpenAI

from app.llm.base import LLMBackend


class OpenAIBackend(LLMBackend):
    """LLM backend that uses the OpenAI API."""

    def __init__(self, api_key: str, model: str) -> None:
        self._api_key = api_key
        self._model = model

    def get_model(self) -> ChatOpenAI:
        return ChatOpenAI(api_key=self._api_key, model=self._model, temperature=0)

    @property
    def model_name(self) -> str:
        return self._model
