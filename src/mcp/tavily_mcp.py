import os
from typing import Any, Dict

import httpx
from fastmcp import FastMCP, tool

app = FastMCP("tavily")

TAVILY_API_KEY = os.environ.get("TAVILY_API_KEY")


@tool(description="Web search via Tavily; returns JSON results")
async def web_search(query: str, max_results: int = 5) -> Dict[str, Any]:
    if not TAVILY_API_KEY:
        return {"error": "TAVILY_API_KEY not set", "query": query}
    url = "https://api.tavily.com/search"
    payload = {"api_key": TAVILY_API_KEY, "query": query, "max_results": max_results}
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.post(url, json=payload)
        r.raise_for_status()
        return r.json()


if __name__ == "__main__":
    host = os.environ.get("MCP_TAVILY_HOST", "127.0.0.1")
    port = int(os.environ.get("MCP_TAVILY_PORT", "8766"))
    app.run(host=host, port=port)
