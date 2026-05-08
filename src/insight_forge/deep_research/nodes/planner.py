from typing import Dict, Any, List
from pydantic import BaseModel, Field
from insight_forge.deep_research.state import ResearchState
from insight_forge.deep_research.models import get_reasoning_model
from langchain_core.messages import SystemMessage, HumanMessage
from insight_forge.logger import get_logger

logger = get_logger(__name__)

class PlannerOutput(BaseModel):
    research_plan: str = Field(description="The detailed research plan in markdown.")
    search_queries: List[str] = Field(description="A list of specific search queries to execute to gather data for this plan.")
    research_subtasks: List[str] = Field(description="A breakdown of specific subtasks for parallel researchers to focus on.")

def planner_node(state: ResearchState) -> Dict[str, Any]:
    """
    Supervisor Planner: Creates a research plan, queries, and specific subtasks.
    """
    topic = state["topic"]
    logger.info("initiating_research_plan", topic=topic)
    depth = state.get("depth") or "Standard"
    audience = state.get("target_audience") or "General Audience"
    focus_areas = state.get("focus_areas") or []
    
    llm = get_reasoning_model()
    structured_llm = llm.with_structured_output(PlannerOutput)
    
    prompt = f"""
    You are an expert Research Supervisor. 
    Your goal is to create a detailed research plan, break it down into subtasks, and generate search queries to research the given topic.
    
    Topic: {topic}
    Depth: {depth}
    Target Audience: {audience}
    Focus Areas: {", ".join(focus_areas) if focus_areas else "None specified"}
    """
    
    human_feedback = state.get("human_feedback")
    if human_feedback:
        prompt += f"\n\nCRITICAL: The user rejected the previous plan with the following feedback:\n'{human_feedback}'\nRevise the plan to address this feedback."
    
    prompt += """
    The resulting plan should outline what topics will be covered.
    Also define 3-5 specific subtasks that will be assigned to specialized researcher agents (e.g., deep reading, fact-checking).
    Generate exactly 3 to 5 search queries that will capture the information needed.
    """
    
    result: PlannerOutput = structured_llm.invoke([
        SystemMessage(content="You are a precise AI Supervisor Planner. Output only valid JSON based on the schema."),
        HumanMessage(content=prompt)
    ])
    
    return {
        "research_plan": result.research_plan,
        "search_queries": result.search_queries,
        "research_subtasks": result.research_subtasks,
        "revision_count": state.get("revision_count", 0),
        "hitl_revision_count": state.get("hitl_revision_count", 0)
    }
