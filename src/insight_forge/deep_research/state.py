from typing import TypedDict, Optional, List, Annotated
import operator

def reducer(a: list, b: list) -> list:
    return a + b

class ResearchState(TypedDict):
    # Inputs
    topic: str
    depth: Optional[str]
    target_audience: Optional[str]
    focus_areas: Optional[List[str]]
    
    # Intermediates
    policy_rejection: Optional[str]
    research_plan: Optional[str]
    research_subtasks: Optional[List[str]]
    plan_approved: Optional[bool]
    human_feedback: Optional[str]
    hitl_revision_count: int
    search_queries: Optional[List[str]]
    
    # We use a reducer to append raw findings from multiple searches if needed
    raw_findings: Annotated[List[str], reducer]
    
    # Synthesized Draft
    draft_report: Optional[str]
    
    # Critic Reflection Loop
    critic_feedback: Optional[str]
    revision_count: int
    
    # Deliverables
    executive_summary: Optional[str]
    comprehensive_findings: Optional[str]
    balanced_perspective: Optional[str]
    actionable_recommendations: Optional[str]
    
    # Final Output
    final_report: Optional[str]
