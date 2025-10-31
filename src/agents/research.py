from typing import TypedDict, List, Dict
import asyncio
import os
from mcp import ClientSession

from src.services import clinicaltrials as ct_service


class LymeState(TypedDict, total=False):
    user_text: str
    treatment_completed: bool
    main_symptom: str
    raw_results: List[Dict]
    error: str


async def _call_mcp_search(query: str, server_url: str) -> List[Dict]:
    async with ClientSession(server_url) as session:
        result = await session.call_tool("clinicaltrials.search_trials", {"query": query, "max_results": 20})
        if isinstance(result, list):
            return result
        if isinstance(result, dict) and "data" in result:
            return result["data"]
        return []


async def _call_direct_search(query: str) -> List[Dict]:
    return await ct_service.search_trials(query, max_results=20)


def research_node(state: LymeState) -> LymeState:
    symptom = (state.get("main_symptom") or "chronic symptoms").strip()
    # Broaden terms to improve hit rate
    query = f"(Post-Treatment Lyme Disease OR PTLDS OR Chronic Lyme) {symptom}"

    use_direct = os.environ.get("USE_DIRECT_CT", "0") == "1"
    try:
        if use_direct:
            results = asyncio.run(_call_direct_search(query))
        else:
            server_url = f"http://{os.environ.get('MCP_CT_HOST','127.0.0.1')}:{os.environ.get('MCP_CT_PORT','8765')}"
            results = asyncio.run(_call_mcp_search(query, server_url))
        state["raw_results"] = results
    except Exception as e:
        state["raw_results"] = []
        state["error"] = f"research_failed: {str(e)}"
    return state
