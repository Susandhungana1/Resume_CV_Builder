from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

from backend.services.llm import optimize_resume
from backend.services.ats_scoring import calculate_ats_score

class ResumeState(TypedDict):
    resume_markdown: str
    job_description: str
    ats_score: int
    feedback: str
    iteration_count: int
    
MAX_ITERATIONS = 3
ATS_THRESHOLD = 75

def optimizer_node(state:ResumeState):
    """Node that calls the LLM to optimize the resume."""
    print(f"--- Optimizing Resume (Iteration {state['iteration_count']}) ---")
    
    new_resume = optimize_resume(
        current_resume=state['resume_markdown'],
        job_description=state['job_description'],
        feedback=state['feedback']
    )
    
    return {
        "resume_markdown": new_resume,
        "iteration_count": state['iteration_count'] + 1
    }
    
def scorer_node(state:ResumeState):
    """Node that calculates the ATS score."""
    print(f"--- Scoring Resume ---")
    
    result = calculate_ats_score(state['resume_markdown'], state['job_description'])
    
    return {
        "ats_score": result['ats_score'],
        "feedback": "\n".join(result['feedback'])
    }
    
def should_continue(state:ResumeState):
    """Decides whether to continue optimization."""
    if state['ats_score'] >= ATS_THRESHOLD:
        print(f"--- Threshold Met ({state['ats_score']}) ---")
        return "end"
    
    if state['iteration_count'] >= MAX_ITERATIONS:
        print("--- Max Iterations Reached ---")
        return "end"
    
    print(f"--- Score {state['ats_score']} below threshold. Looping... ---")
    return "optimize"

def build_resume_graph():
    workflow = StateGraph(ResumeState)
    
    workflow.add_node("optimizer", optimizer_node)
    workflow.add_node("scorer", scorer_node)
    
    workflow.set_entry_point("optimizer")
    workflow.add_edge("optimizer", "scorer")
    workflow.add_conditional_edges(
        "scorer",
        should_continue,
        {
            "optimize": "optimizer",
            "end": END
        }
    )
    return workflow

def run_resume_optimization(initial_resume: str, job_desc: str):
    app = build_resume_graph().compile()
    
    initial_state: ResumeState = {
        "resume_markdown": initial_resume,
        "job_description": job_desc,
        "ats_score": 0,
        "feedback": "",
        "iteration_count": 0
    }
    
    final_state = app.invoke(initial_state)
    return final_state
    