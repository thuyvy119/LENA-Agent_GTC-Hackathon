from typing import Any, Dict, List
import httpx

CT_API_BASE = "https://clinicaltrials.gov/api/v2/studies"


async def search_trials(query: str, max_results: int = 20) -> List[Dict[str, Any]]:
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
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(CT_API_BASE, params=params)
        r.raise_for_status()
        data = r.json()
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
