from typing import TypedDict, Optional


class LymeState(TypedDict, total=False):
    user_text: str
    treatment_completed: Optional[bool]
    main_symptom: Optional[str]
    raw_results: list
    filtered_trials: list
    summary: str


def intake_node(state: LymeState) -> LymeState:
    # For hackathon simplicity, try to parse from user_text, else leave None and rely on CLI args
    text = (state.get("user_text") or "").lower()
    treatment_completed = state.get("treatment_completed")
    if treatment_completed is None:
        if "completed" in text or "finished" in text:
            treatment_completed = True
        elif "no treatment" in text or "not treated" in text:
            treatment_completed = False

    main_symptom = state.get("main_symptom") or None
    for symptom in ["joint pain", "fatigue", "brain fog", "neuropathy", "sleep"]:
        if symptom in text:
            main_symptom = symptom
            break

    state.update({
        "treatment_completed": treatment_completed,
        "main_symptom": main_symptom,
    })
    return state
