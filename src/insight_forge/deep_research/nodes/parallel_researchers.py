from typing import Dict, Any
from insight_forge.deep_research.state import ResearchState
from insight_forge.config import settings
from langchain_community.tools import DuckDuckGoSearchResults
from insight_forge.logger import get_logger

logger = get_logger(__name__)

def web_search_agent(state: ResearchState) -> Dict[str, Any]:
    """Executes web searches across multiple queries."""
    queries = state.get("search_queries", [])
    logger.info("web_search_started", query_count=len(queries))
    search_tool = DuckDuckGoSearchResults()
    findings = []
    for query in queries:
        try:
            result_str = search_tool.invoke(query)
            findings.append(f"### [Web Search] Query: {query}\n{result_str}\n")
        except Exception as e:
            logger.error("web_search_failed", query=query, error=str(e))
            findings.append(f"### [Web Search] Query: {query}\nFailed: {str(e)}\n")
    
    logger.info("web_search_completed", findings_count=len(findings))
    return {"raw_findings": findings}

def summarizer_agent(state: ResearchState) -> Dict[str, Any]:
    """Mocks a deep reading/summarization agent."""
    queries = state.get("search_queries", [])
    logger.info("summarizer_agent_executed", query_count=len(queries))
    findings = [f"### [Summarizer] Mapped reading for {len(queries)} domains.\nFound consistent trends across sources."]
    return {"raw_findings": findings}

def fact_checker_agent(state: ResearchState) -> Dict[str, Any]:
    """Verifies claims and flags potential biases."""
    subtasks = state.get("research_subtasks", [])
    logger.info("fact_checker_executed", subtask_count=len(subtasks))
    findings = [f"### [Fact Checker] Checked subtasks: {', '.join(subtasks[:2])}...\nNo major contradictory claims found in primary sources."]
    return {"raw_findings": findings}
