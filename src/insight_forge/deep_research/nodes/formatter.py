from typing import Dict, Any
from insight_forge.deep_research.state import ResearchState
from insight_forge.deep_research.models import get_reasoning_model
from langchain_core.messages import SystemMessage, HumanMessage
from insight_forge.logger import get_logger

logger = get_logger(__name__)

def formatter_node(state: ResearchState) -> Dict[str, Any]:
    """Ensures professional structure and maps to PRD deliverables."""
    logger.info("formatting_final_report", topic=state["topic"])
    draft = state.get("draft_report", "")
    
    llm = get_reasoning_model()
    
    prompt = f"""
    You are an Output Formatter.
    Take the following approved draft report and format it strictly into the 4 deliverables:
    1. Executive Summary
    2. Comprehensive Findings
    3. Balanced Perspective
    4. Actionable Recommendations
    
    Ensure professional structure and markdown formatting.
    
    Draft Report:
    {draft}
    """
    
    response = llm.invoke([
        SystemMessage(content="You are a professional report formatter."),
        HumanMessage(content=prompt)
    ])
    
    content = response.content
    if isinstance(content, list):
        # If the LLM returns a list of blocks, extract the text
        text_parts = []
        for block in content:
            if isinstance(block, dict) and "text" in block:
                text_parts.append(block["text"])
            elif isinstance(block, str):
                text_parts.append(block)
            else:
                text_parts.append(str(block))
        content = "\n".join(text_parts)
    else:
        content = str(content)
        
    return {"final_report": content}
