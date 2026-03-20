from functools import partial
from langgraph.graph import StateGraph, END

from nodes import ScreeningState, validate_inputs, analyze_resumes, rank_candidates


def build_screening_graph(api_key: str):
    """
    Builds and compiles the LangGraph screening pipeline.

    Flow:
        validate_inputs → analyze_resumes → rank_candidates → END
    """

    # Bind api_key to nodes that need it
    analyze_fn = partial(analyze_resumes, api_key=api_key)
    rank_fn = partial(rank_candidates, api_key=api_key)

    # ── Build Graph ────────────────────────────────────────────────────────────
    builder = StateGraph(ScreeningState)

    builder.add_node("validate_inputs", validate_inputs)
    builder.add_node("analyze_resumes", analyze_fn)
    builder.add_node("rank_candidates", rank_fn)

    # ── Edges ──────────────────────────────────────────────────────────────────
    builder.set_entry_point("validate_inputs")

    # After validation: if error, stop; otherwise continue
    builder.add_conditional_edges(
        "validate_inputs",
        lambda state: "error" if state.get("error") else "continue",
        {
            "error": END,
            "continue": "analyze_resumes",
        }
    )

    builder.add_edge("analyze_resumes", "rank_candidates")
    builder.add_edge("rank_candidates", END)

    return builder.compile()


def run_screening(api_key: str, job_description: str, resumes: list) -> dict:
    """
    Entry point: runs the full screening graph.

    Args:
        api_key: Mistral API key
        job_description: JD text
        resumes: list of {"name": str, "text": str}

    Returns:
        Final state dict with evaluations, ranked_results, error
    """
    graph = build_screening_graph(api_key)

    initial_state: ScreeningState = {
        "job_description": job_description,
        "resumes": resumes,
        "evaluations": [],
        "ranked_results": [],
        "error": "",
    }

    final_state = graph.invoke(initial_state)
    return final_state