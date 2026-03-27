from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "postgresql+asyncpg://finagents:changeme@postgres:5432/finagents"
    TRANSACTIONS_SERVICE_URL: str = "http://service-transactions:8002"
    RISK_SERVICE_URL: str = "http://service-risk-engine:8003"
    REPORTING_SERVICE_URL: str = "http://service-reporting:8005"

    LLM_BACKEND: str = "ollama"
    OLLAMA_BASE_URL: str = "http://ollama:11434"
    OLLAMA_MODEL: str = "llama3.2"
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4o-mini"

    model_config = {"env_file": ".env", "extra": "ignore"}


settings = Settings()
