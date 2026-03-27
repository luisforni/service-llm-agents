import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.database import create_all_tables
from app.llm.factory import LLMProviderFactory
from app.routers import health, runs, sessions
from app.services.agent_service import AgentService

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    await create_all_tables()

    try:
        llm_backend = LLMProviderFactory.create()
        llm = llm_backend.get_model()
        app.state.agent_service = AgentService(llm)
        logger.info("LLM backend: %s (%s)", type(llm_backend).__name__, llm_backend.model_name)
    except Exception as exc:
        logger.warning("LLM initialisation failed (%s) — agent runs will degrade gracefully.", exc)
        app.state.agent_service = None

    yield


app = FastAPI(
    title="FinAgents – LLM Agents Service",
    version="0.1.0",
    description=(
        "Multi-agent financial analysis using LangGraph. "
        "DataCollector → RiskAnalyst → ExecutiveWriter pipeline. "
        "MCP server available at /mcp."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(sessions.router)
app.include_router(runs.router)
