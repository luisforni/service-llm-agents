import os

import pytest

from app.llm.factory import LLMProviderFactory
from app.llm.ollama_backend import OllamaBackend
from app.llm.openai_backend import OpenAIBackend


def test_factory_returns_ollama_by_default(monkeypatch):
    monkeypatch.setenv("LLM_BACKEND", "ollama")
    import importlib
    import app.core.config as cfg_module
    importlib.reload(cfg_module)
    import app.llm.factory as factory_module
    importlib.reload(factory_module)
    from app.llm.factory import LLMProviderFactory as Factory
    backend = Factory.create()
    assert isinstance(backend, OllamaBackend)


def test_factory_returns_openai_when_configured(monkeypatch):
    monkeypatch.setenv("LLM_BACKEND", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    import importlib
    import app.core.config as cfg_module
    importlib.reload(cfg_module)
    import app.llm.factory as factory_module
    importlib.reload(factory_module)
    from app.llm.factory import LLMProviderFactory as Factory
    backend = Factory.create()
    assert isinstance(backend, OpenAIBackend)
