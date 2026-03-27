"""
ExecutiveWriter node – translates technical analysis into an executive summary.
"""
from langchain_core.language_models import BaseChatModel
from langchain_core.messages import HumanMessage, SystemMessage

from app.agents.state import AgentState

_SYSTEM_PROMPT = (
    "You are a senior financial advisor writing for C-level executives. "
    "Transform the technical risk analysis into clear, actionable business insights. "
    "Use plain language, avoid jargon, and focus on: "
    "1) Key findings, 2) Business impact, 3) Recommended actions. "
    "Maximum 2 paragraphs."
)


async def executive_writer_node(state: AgentState, llm: BaseChatModel) -> AgentState:
    errors: list[str] = list(state.get("errors", []))

    human_content = (
        f"User question: {state['user_message']}\n\n"
        f"Technical analysis:\n{state.get('technical_analysis', '')}\n\n"
        "Write an executive summary."
    )

    try:
        response = await llm.ainvoke(
            [SystemMessage(content=_SYSTEM_PROMPT), HumanMessage(content=human_content)]
        )
        executive_summary = response.content
    except Exception as exc:
        errors.append(f"ExecutiveWriter LLM: {exc}")
        executive_summary = (
            "Executive summary unavailable (LLM offline). "
            "Please review the technical analysis below."
        )

    final_response = (
        "## FinAgents Financial Analysis\n\n"
        "### Executive Summary\n\n"
        f"{executive_summary}\n\n"
        "---\n\n"
        "### Technical Analysis\n\n"
        f"{state.get('technical_analysis', '_Not available._')}"
    )

    if state.get("errors"):
        final_response += (
            "\n\n---\n\n"
            "_Warnings: " + " | ".join(state["errors"]) + "_"
        )

    return {
        **state,
        "executive_summary": executive_summary,
        "final_response": final_response,
        "errors": errors,
    }
