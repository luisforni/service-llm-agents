"""
MCP (Model Context Protocol) Server for FinAgents.

Exposes financial data tools as MCP resources so any MCP-compatible
client (Claude Desktop, Continue.dev, etc.) can call them directly.

Tools exposed:
  - get_transactions(account_id, date_from?, date_to?, limit?)
  - get_risk_summary(entity_id, entity_type)
  - create_report(user_id, report_type, title, params?)
  - analyze_risk(entity_id, entity_type, transactions)

The server is mounted at /mcp in the FastAPI app via lifespan.
"""
import json
import logging

import httpx
from mcp.server import Server
from mcp.server.streamable_http import StreamableHTTPServerTransport
from mcp.types import TextContent, Tool

from app.core.config import settings

logger = logging.getLogger(__name__)

mcp_server = Server("finagents-mcp")


@mcp_server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_transactions",
            description=(
                "Fetch paginated transactions for a specific account. "
                "Returns up to 'limit' transactions ordered by date descending."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "account_id": {"type": "string", "description": "Account UUID"},
                    "date_from": {"type": "string", "description": "ISO 8601 date (optional)"},
                    "date_to": {"type": "string", "description": "ISO 8601 date (optional)"},
                    "limit": {"type": "integer", "description": "Max results (default 50)"},
                },
                "required": ["account_id"],
            },
        ),
        Tool(
            name="get_risk_summary",
            description="Get the latest risk score and contributing factors for an entity.",
            inputSchema={
                "type": "object",
                "properties": {
                    "entity_id": {"type": "string", "description": "Entity UUID (account or user)"},
                    "entity_type": {
                        "type": "string",
                        "enum": ["account", "user"],
                        "description": "Type of entity",
                    },
                },
                "required": ["entity_id", "entity_type"],
            },
        ),
        Tool(
            name="create_report",
            description="Generate and store a financial report for a user.",
            inputSchema={
                "type": "object",
                "properties": {
                    "user_id": {"type": "string", "description": "User UUID"},
                    "report_type": {
                        "type": "string",
                        "enum": ["monthly_summary", "risk_analysis", "executive_brief", "custom"],
                    },
                    "title": {"type": "string", "description": "Report title"},
                    "params": {
                        "type": "object",
                        "description": "Additional report parameters",
                    },
                },
                "required": ["user_id", "report_type", "title"],
            },
        ),
        Tool(
            name="analyze_risk",
            description=(
                "Run real-time risk analysis on a set of transactions. "
                "Returns score (0-1), level, and per-strategy factors."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "entity_id": {"type": "string"},
                    "entity_type": {"type": "string", "enum": ["account", "user", "transaction"]},
                    "transactions": {
                        "type": "array",
                        "items": {"type": "object"},
                        "description": "List of transaction objects",
                    },
                },
                "required": ["entity_id", "entity_type", "transactions"],
            },
        ),
    ]


@mcp_server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            if name == "get_transactions":
                params = {
                    "account_id": arguments["account_id"],
                    "size": arguments.get("limit", 50),
                }
                if arguments.get("date_from"):
                    params["date_from"] = arguments["date_from"]
                if arguments.get("date_to"):
                    params["date_to"] = arguments["date_to"]
                resp = await client.get(
                    f"{settings.TRANSACTIONS_SERVICE_URL}/transactions", params=params
                )
                return [TextContent(type="text", text=json.dumps(resp.json(), indent=2))]

            elif name == "get_risk_summary":
                resp = await client.get(
                    f"{settings.RISK_SERVICE_URL}/scores/{arguments['entity_id']}"
                )
                return [TextContent(type="text", text=json.dumps(resp.json(), indent=2))]

            elif name == "create_report":
                payload = {
                    "user_id": arguments["user_id"],
                    "report_type": arguments["report_type"],
                    "title": arguments["title"],
                    "params": arguments.get("params", {}),
                }
                resp = await client.post(
                    f"{settings.REPORTING_SERVICE_URL}/reports", json=payload
                )
                return [TextContent(type="text", text=json.dumps(resp.json(), indent=2))]

            elif name == "analyze_risk":
                payload = {
                    "entity_id": arguments["entity_id"],
                    "entity_type": arguments["entity_type"],
                    "transactions": arguments["transactions"],
                }
                resp = await client.post(
                    f"{settings.RISK_SERVICE_URL}/scores", json=payload
                )
                return [TextContent(type="text", text=json.dumps(resp.json(), indent=2))]

            else:
                return [TextContent(type="text", text=f"Unknown tool: {name}")]

        except Exception as exc:
            logger.error("MCP tool %s failed: %s", name, exc)
            return [TextContent(type="text", text=f"Tool error ({name}): {exc}")]
