"""
LangGraph graph – Financial Analyst multi-agent pipeline.

Flow:
  DataCollector → RiskAnalyst → ExecutiveWriter → END

Each node has a single responsibility (SRP).
The LLM is injected so it can be swapped via the Factory (DIP).
"""
import functools

from langchain_core.language_models import BaseChatModel
from langgraph.graph import END, StateGraph

from app.agents.nodes.data_collector import data_collector_node
from app.agents.nodes.executive_writer import executive_writer_node
from app.agents.nodes.risk_analyst import risk_analyst_node
from app.agents.state import AgentState


def build_financial_analyst_graph(llm: BaseChatModel):
    """
    Builds and compiles the LangGraph agent graph.
    Returns a compiled graph ready for ainvoke().
    """
    risk_analyst = functools.partial(risk_analyst_node, llm=llm)
    executive_writer = functools.partial(executive_writer_node, llm=llm)

    graph = StateGraph(AgentState)

    graph.add_node("data_collector", data_collector_node)
    graph.add_node("risk_analyst", risk_analyst)
    graph.add_node("executive_writer", executive_writer)

    graph.set_entry_point("data_collector")
    graph.add_edge("data_collector", "risk_analyst")
    graph.add_edge("risk_analyst", "executive_writer")
    graph.add_edge("executive_writer", END)

    return graph.compile()
