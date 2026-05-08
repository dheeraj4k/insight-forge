from langgraph.graph import StateGraph, START, END
from insight_forge.deep_research.state import ResearchState
from insight_forge.deep_research.nodes.planner import planner_node
from insight_forge.deep_research.nodes.parallel_researchers import web_search_agent, summarizer_agent, fact_checker_agent
from insight_forge.deep_research.nodes.synthesizer import synthesizer_node
from insight_forge.deep_research.nodes.critic import critic_node
from insight_forge.deep_research.nodes.formatter import formatter_node
from insight_forge.deep_research.nodes.policy_checker import policy_checker_node
from typing import Literal

def hitl_node(state: ResearchState):
    """
    A dummy node that acts as an interrupt point for human-in-the-loop.
    The graph will be configured to interrupt before this node.
    """
    return {}

def fan_out_node(state: ResearchState):
    """Dummy node to fan out to researchers after approval."""
    return {}

def policy_router(state: ResearchState) -> Literal["planner", "END"]:
    if state.get("policy_rejection"):
        return "END"
    return "planner"

def hitl_router(state: ResearchState) -> Literal["approved", "rejected"]:
    if state.get("plan_approved", True):
        return "approved"
    return "rejected"

def critic_router(state: ResearchState) -> Literal["synthesizer", "formatter"]:
    """Routes based on critic feedback and revision counts."""
    feedback = state.get("critic_feedback", "")
    revisions = state.get("revision_count", 0)
    
    if feedback == "APPROVED" or revisions >= 3:
        return "formatter"
    
    return "synthesizer"

def build_graph() -> StateGraph:
    workflow = StateGraph(ResearchState)
    
    # Add nodes
    workflow.add_node("policy_checker", policy_checker_node)
    workflow.add_node("planner", planner_node)
    workflow.add_node("hitl_checkpoint", hitl_node)
    
    # Parallel Researchers
    workflow.add_node("web_search_agent", web_search_agent)
    workflow.add_node("summarizer_agent", summarizer_agent)
    workflow.add_node("fact_checker_agent", fact_checker_agent)
    
    # Add fan out node
    workflow.add_node("fan_out_node", fan_out_node)
    
    # Synthesis & Reflection
    workflow.add_node("synthesizer", synthesizer_node)
    workflow.add_node("critic", critic_node)
    
    # Output
    workflow.add_node("formatter", formatter_node)
    
    # Edges
    workflow.add_edge(START, "policy_checker")
    
    # Policy Routing
    workflow.add_conditional_edges(
        "policy_checker",
        policy_router,
        {
            "END": END,
            "planner": "planner"
        }
    )
    
    workflow.add_edge("planner", "hitl_checkpoint")
    
    # HITL Routing
    workflow.add_conditional_edges(
        "hitl_checkpoint",
        hitl_router,
        {
            "approved": "fan_out_node",
            "rejected": "planner"
        }
    )
    
    # Fan-out to researchers
    workflow.add_edge("fan_out_node", "web_search_agent")
    workflow.add_edge("fan_out_node", "summarizer_agent")
    workflow.add_edge("fan_out_node", "fact_checker_agent")
    
    # Fan-in to synthesizer
    workflow.add_edge("web_search_agent", "synthesizer")
    workflow.add_edge("summarizer_agent", "synthesizer")
    workflow.add_edge("fact_checker_agent", "synthesizer")
    
    # Synthesis -> Critic
    workflow.add_edge("synthesizer", "critic")
    
    # Critic Reflection Loop (Conditional Edge)
    workflow.add_conditional_edges(
        "critic",
        critic_router,
        {
            "synthesizer": "synthesizer",
            "formatter": "formatter"
        }
    )
    
    workflow.add_edge("formatter", END)
    
    return workflow

# Compile the graph
graph_builder = build_graph()
