from typing import Dict, Any
from insight_forge.deep_research.state import ResearchState
from insight_forge.mcp_client import check_policy_sync
from insight_forge.logger import get_logger

logger = get_logger(__name__)

def policy_checker_node(state: ResearchState) -> Dict[str, Any]:
    """
    Checks the user's topic against the company policy database via the MCP Server.
    If restricted, it sets the policy_rejection message.
    """
    topic = state["topic"]
    logger.info("checking_policy_restriction", topic=topic)
    
    result = check_policy_sync(topic)
    
    if result.get("is_restricted"):
        policy = result.get("matched_policy", {})
        rejection_msg = (
            f"The requested topic '{topic}' violates company policy.\n\n"
            f"**Restricted Category:** {policy.get('topic', 'Unknown')}\n"
            f"**Reason:** {policy.get('reason', 'Classified as restricted.')}\n"
            f"**Severity:** {policy.get('severity_level', 'UNKNOWN')}"
        )
        logger.warning("policy_violation_detected", topic=topic, matched_policy=policy.get('topic'))
        return {"policy_rejection": rejection_msg}
    
    logger.info("policy_check_passed", topic=topic)
    return {"policy_rejection": None}
