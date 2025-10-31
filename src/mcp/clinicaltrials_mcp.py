import os
from typing import Any, Dict, List

import httpx
from fastmcp import FastMCP, tool

CT_API_BASE = "https://clinicaltrials.gov/api/v2/studies"

app = FastMCP("clinicaltrials")


async def _fetch_json(url: str, params: Dict[str, Any]) -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        return r.json()


@tool(description="Search ClinicalTrials.gov; returns lightweight trial summaries")
async def search_trials(query: str, max_results: int = 20) -> List[Dict[str, Any]]:
    """Search trials by free-text query. Returns at most max_results items with key fields.

    Example query: "Post-Treatment Lyme Disease joint pain"
    """
    # The v2 API supports query.term; limit fields to keep output small
    params = {
        "format": "json",
        "query.term": query,
        "pageSize": max(1, min(max_results, 50)),
        "fields": ",".join([
            "NCTId",
            "BriefTitle",
            "OverallStatus",
            "Condition",
            "LocationFacility",
            "PrimaryOutcomeMeasure",
            "PrimaryOutcomeDescription",
            "InclusionCriteria",
            "ExclusionCriteria",
        ]),
    }
    data = await _fetch_json(CT_API_BASE, params)
    studies = data.get("studies", [])

    results: List[Dict[str, Any]] = []
    for s in studies:
        protocol = s.get("protocolSection", {})
        id_module = protocol.get("identificationModule", {})
        desc_module = protocol.get("descriptionModule", {})
        status_module = protocol.get("statusModule", {})
        outcomes_module = protocol.get("outcomesModule", {})
        eligibility_module = protocol.get("eligibilityModule", {})
        contacts_module = protocol.get("contactsLocationsModule", {})

        results.append({
            "nct_id": id_module.get("nctId"),
            "title": id_module.get("briefTitle") or s.get("briefTitle"),
            "status": status_module.get("overallStatus"),
            "conditions": protocol.get("conditionsModule", {}).get("conditions"),
            "locations": contacts_module.get("locations", []),
            "primary_outcomes": outcomes_module.get("primaryOutcomes", []),
            "inclusion": eligibility_module.get("eligibilityCriteria"),
            "exclusion": eligibility_module.get("exclusionCriteria"),
            "brief_summary": desc_module.get("briefSummary"),
        })
    return results


@tool(description="Fetch detailed trial by NCT ID")
async def get_trial(nct_id: str) -> Dict[str, Any]:
    params = {
        "format": "json",
        "query.term": nct_id,
        "pageSize": 1,
    }
    data = await _fetch_json(CT_API_BASE, params)
    studies = data.get("studies", [])
    return studies[0] if studies else {}


if __name__ == "__main__":
    host = os.environ.get("MCP_CT_HOST", "127.0.0.1")
    port = int(os.environ.get("MCP_CT_PORT", "8765"))
    app.run(host=host, port=port)
