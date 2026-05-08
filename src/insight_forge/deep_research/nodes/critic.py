from typing import Dict, Any
from pydantic import BaseModel, Field
from insight_forge.deep_research.state import ResearchState
from insight_forge.deep_research.models import get_critic_model
from langchain_core.messages import SystemMessage, HumanMessage
from insight_forge.logger import get_logger

logger = get_logger(__name__)

class CriticOutput(BaseModel):
    feedback: str = Field(description="Detailed feedback on the draft. Or 'APPROVED' if it is perfect.")
    approved: bool = Field(description="True if the draft meets all quality standards.")

def critic_node(state: ResearchState) -> Dict[str, Any]:
    """Reviews draft for gaps, bias, citation quality, and suggests improvements."""
    draft = state.get("draft_report", "")
    topic = state["topic"]
    logger.info("evaluating_draft", topic=topic, revision_count=state.get("revision_count", 0))
    
    llm = get_critic_model()
    structured_llm = llm.with_structured_output(CriticOutput)
    
    prompt = f"""
    You are a stringent Critic Agent.
    Review the following draft report on "{topic}".
    Look for:
    1. Information gaps.
    2. Lack of citations or vague claims.
    3. Bias.
    
    If it passes, set approved to True and feedback to 'APPROVED'.
    If it fails, provide detailed feedback on what needs to be fixed.
    
    Draft Report:
    {draft}
    """
    
    result: CriticOutput = structured_llm.invoke([
        SystemMessage(content="You are an expert critic. Evaluate the draft rigorously."),
        HumanMessage(content=prompt)
    ])
    
    return {
        "critic_feedback": result.feedback if not result.approved else "APPROVED",
        "revision_count": state.get("revision_count", 0) + 1
    }
