from typing import TypedDict
from langgraph.graph import StateGraph, END

from src.agents.intake import intake_node
from src.agents.research import research_node
from src.agents.eligibility import eligibility_node
from src.agents.summary import summary_node


class GraphState(TypedDict, total=False):
    user_text: str
    treatment_completed: bool
    main_symptom: str
    raw_results: list
    filtered_trials: list
    summary: str


def build_graph():
    workflow = StateGraph(GraphState)
    workflow.add_node("intake", intake_node)
    workflow.add_node("research", research_node)
    workflow.add_node("eligibility", eligibility_node)
    # Use a node name that does not collide with state key 'summary'
    workflow.add_node("summarize", summary_node)

    workflow.set_entry_point("intake")
    workflow.add_edge("intake", "research")
    workflow.add_edge("research", "eligibility")
    workflow.add_edge("eligibility", "summarize")
    workflow.add_edge("summarize", END)

    return workflow.compile()
