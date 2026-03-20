import json
from typing import TypedDict, List, Dict, Any

from langchain_mistralai import ChatMistralAI
from langchain_core.messages import HumanMessage

from prompts import RESUME_ANALYSIS_PROMPT, RANKING_PROMPT
from utils import clean_json_response


# ─── State Schema ────────────────────────────────────────────────────────────

class ScreeningState(TypedDict):
    job_description: str
    resumes: List[Dict[str, str]]   # [{"name": ..., "text": ...}]
    evaluations: List[Dict]          # filled after analyze_resumes
    ranked_results: List[Dict]       # filled after rank_candidates
    error: str                       # error message if any step fails


# ─── LLM Factory ─────────────────────────────────────────────────────────────

def get_llm(api_key: str) -> ChatMistralAI:
    return ChatMistralAI(
        model="mistral-small-latest",   # Free-tier Mistral model
        api_key=api_key,
        temperature=0.1,
    )


# ─── Node 1: Validate Inputs ──────────────────────────────────────────────────

def validate_inputs(state: ScreeningState) -> ScreeningState:
    """Check that JD and at least one resume are provided."""
    if not state.get("job_description", "").strip():
        return {**state, "error": "Job description is empty."}
    if not state.get("resumes"):
        return {**state, "error": "No resumes provided."}
    return {**state, "error": ""}


# ─── Node 2: Analyze Each Resume ─────────────────────────────────────────────

def analyze_resumes(state: ScreeningState, api_key: str) -> ScreeningState:
    """Send each resume + JD to Mistral and collect structured evaluations."""
    if state.get("error"):
        return state

    llm = get_llm(api_key)
    evaluations = []

    for resume in state["resumes"]:
        prompt = RESUME_ANALYSIS_PROMPT.format(
            job_description=state["job_description"],
            resume_text=resume["text"],
            candidate_name=resume["name"],
        )
        try:
            response = llm.invoke([HumanMessage(content=prompt)])
            raw = clean_json_response(response.content)
            evaluation = json.loads(raw)
            evaluations.append(evaluation)
        except json.JSONDecodeError as e:
            # If parsing fails, add a placeholder with error info
            evaluations.append({
                "candidate_name": resume["name"],
                "score": 0,
                "strengths": [],
                "gaps": [f"Parse error: {str(e)}"],
                "recommendation": "Not Fit",
                "summary": "Could not parse LLM response."
            })
        except Exception as e:
            evaluations.append({
                "candidate_name": resume["name"],
                "score": 0,
                "strengths": [],
                "gaps": [f"API error: {str(e)}"],
                "recommendation": "Not Fit",
                "summary": "API call failed."
            })

    return {**state, "evaluations": evaluations}


# ─── Node 3: Rank Candidates ──────────────────────────────────────────────────

def rank_candidates(state: ScreeningState, api_key: str) -> ScreeningState:
    """Ask Mistral to rank all candidates and produce one-liner justifications."""
    if state.get("error"):
        return state
    if not state.get("evaluations"):
        return {**state, "error": "No evaluations to rank."}

    llm = get_llm(api_key)
    prompt = RANKING_PROMPT.format(
        evaluations=json.dumps(state["evaluations"], indent=2)
    )

    try:
        response = llm.invoke([HumanMessage(content=prompt)])
        raw = clean_json_response(response.content)
        ranked = json.loads(raw)
    except Exception as e:
        # Fallback: sort by score locally
        ranked = sorted(state["evaluations"], key=lambda x: x.get("score", 0), reverse=True)
        ranked = [
            {
                "rank": i + 1,
                "candidate_name": r.get("candidate_name", "Unknown"),
                "score": r.get("score", 0),
                "recommendation": r.get("recommendation", ""),
                "one_liner": r.get("summary", "")
            }
            for i, r in enumerate(ranked)
        ]

    return {**state, "ranked_results": ranked}