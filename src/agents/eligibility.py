from typing import TypedDict, List, Dict
from src.llm.nemotron_openrouter import NemotronOpenRouter

class LymeState(TypedDict, total=False):
    filtered_trials: List[Dict]
    raw_results: List[Dict]
    summary: str
    main_symptom: str

SYSTEM_SUMMARY = (
    "You are a patient advocate. Write in clear, simple language. "
    "Return a short list of at most 3 trials with title, where, and purpose."
)

def summary_node(state: LymeState) -> LymeState:
    trials = state.get("filtered_trials") or []

    # Fallback: if no filtered trials, use raw results (first 3)
    if not trials and state.get("raw_results"):
        trials = state["raw_results"][:3]

    if not trials:
        state["summary"] = "No trials found."
        return state

    # Build prompt for LLM
    user_text = f"Summarize these trials for a patient with PTLDS focusing on their main symptom.\n\n"
    user_text += f"Main symptom: {state.get('main_symptom') or 'N/A'}\n\n"
    for i, t in enumerate(trials, 1):
        user_text += f"{i}. Title: {t.get('title')}\n"
        user_text += f"   NCT: {t.get('nct_id')}\n"
        locs = t.get("locations") or []
        if locs:
            loc_str = ", ".join([l.get("facility", "") or l.get("name", "") for l in locs if isinstance(l, dict)])
            user_text += f"   Locations: {loc_str}\n"
        po = t.get("primary_outcomes") or []
        if po and isinstance(po, list):
            measures = "; ".join([o.get("measure", "") for o in po if isinstance(o, dict)])
            user_text += f"   Primary outcomes: {measures}\n"
        user_text += "\n"

    # Call LLM
    try:
        llm = NemotronOpenRouter()
        content = llm.chat(
            [
                {"role": "system", "content": SYSTEM_SUMMARY},
                {"role": "user", "content": user_text},
            ],
            temperature=0.3,
            max_tokens=700
        )
        state["summary"] = content

    except Exception as e:
        # Fallback summary without LLM
        lines = ["Summary unavailable (LLM error). Here are the top trials:"]
        for t in trials:
            title = t.get("title") or "Untitled"
            nct = t.get("nct_id") or "N/A"
            lines.append(f"- {title} (NCT: {nct})")
        lines.append(f"Reason: {str(e)}")
        state["summary"] = "\n".join(lines)

    return state
