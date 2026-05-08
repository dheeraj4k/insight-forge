from insight_forge.deep_research.graph import graph_builder
from langgraph.checkpoint.memory import MemorySaver

def test_graph_policy_rejection(mock_policy_sync, mock_llms):
    """Integration: Test DAG immediately terminates on policy rejection."""
    mock_policy_sync.return_value = {"is_restricted": True, "matched_policy": {"topic": "politics"}}
    
    # We compile the graph directly without HITL pause just to test routing
    graph = graph_builder.compile()
    
    initial_state = {"topic": "politics test"}
    final_state = graph.invoke(initial_state)
    
    assert final_state["policy_rejection"] is not None
    # Planner should not have run, so research_plan should be None or missing
    assert final_state.get("research_plan") is None

def test_graph_hitl_pause_and_resume(mock_policy_sync, mock_llms, mock_search_tool):
    """Integration: Test the DAG pauses at HITL and resumes on approval."""
    
    # Setup mocks
    mock_llms.set_structured_output("PlannerOutput", {
        "research_plan": "Mock Plan",
        "search_queries": ["query1"],
        "research_subtasks": ["subtask1"]
    })
    
    mock_llms.set_structured_output("CriticOutput", {
        "feedback": "APPROVED",
        "approved": True
    })
    
    checkpointer = MemorySaver()
    graph = graph_builder.compile(
        checkpointer=checkpointer,
        interrupt_before=["hitl_checkpoint"]
    )
    
    config = {"configurable": {"thread_id": "test_thread_1"}}
    initial_state = {"topic": "safe topic"}
    
    # Run until interrupt
    for event in graph.stream(initial_state, config):
        pass
        
    state_after_plan = graph.get_state(config)
    assert "hitl_checkpoint" in state_after_plan.next
    assert state_after_plan.values["research_plan"] == "Mock Plan"
    
    # Approve and resume
    graph.update_state(config, {"plan_approved": True})
    for event in graph.stream(None, config):
        pass
        
    final_state = graph.get_state(config)
    # Critic approved instantly, so final_report should be generated
    assert "final_report" in final_state.values
    assert final_state.values["final_report"] == "Mocked Global Output" # Formatter node output
