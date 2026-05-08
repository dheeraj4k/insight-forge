from typing import Dict, Any
from insight_forge.deep_research.state import ResearchState
from insight_forge.deep_research.models import get_reasoning_model
from langchain_core.messages import SystemMessage, HumanMessage
from insight_forge.logger import get_logger

logger = get_logger(__name__)

def synthesizer_node(state: ResearchState) -> Dict[str, Any]:
    """Merges findings, identifies contradictions, and generates insights."""
    logger.info("synthesizing_draft_report", topic=state["topic"])
    llm = get_reasoning_model()
    raw_findings = "\n".join(state.get("raw_findings", []))
    subtasks = "\n".join(state.get("research_subtasks", []))
    critic_feedback = state.get("critic_feedback", "")
    
    prompt = f"""
    You are an expert Synthesizer Agent.
    Based on the raw findings and subtasks below, write a comprehensive draft report on the topic: "{state['topic']}".
    Merge findings, identify insights, and ensure all subtasks are addressed.
    
    Subtasks:
    {subtasks}
    
    Raw Findings:
    {raw_findings}
    """
    
    if critic_feedback:
        prompt += f"\n\nCRITIC FEEDBACK TO ADDRESS IN THIS REVISION:\n{critic_feedback}"
        
    response = llm.invoke([
        SystemMessage(content="You are a data synthesizer. Produce a well-structured markdown draft report from the findings."),
        HumanMessage(content=prompt)
    ])
    
    return {"draft_report": response.content}
