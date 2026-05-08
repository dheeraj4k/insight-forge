from insight_forge.deep_research.nodes.policy_checker import policy_checker_node
from insight_forge.deep_research.nodes.planner import planner_node
from insight_forge.deep_research.nodes.critic import critic_node

def test_policy_checker_safe(mock_policy_sync):
    """Test policy checker allows safe topics."""
    state = {"topic": "Solar in Bengaluru"}
    result = policy_checker_node(state)
    assert result["policy_rejection"] is None

def test_policy_checker_restricted(mock_policy_sync):
    """Test policy checker rejects restricted topics and populates message."""
    mock_policy_sync.return_value = {
        "is_restricted": True,
        "matched_policy": {"topic": "politics", "reason": "Restricted", "severity_level": "HIGH"}
    }
    state = {"topic": "Local Elections"}
    result = policy_checker_node(state)
    assert "violates company policy" in result["policy_rejection"]
    assert "politics" in result["policy_rejection"]

def test_planner_node_execution(mock_llms):
    """Test planner node generates plan and queries."""
    # Setup mock structured output
    mock_llms.set_structured_output("PlannerOutput", {
        "research_plan": "Mock Plan",
        "search_queries": ["query1", "query2"],
        "research_subtasks": ["subtask1"]
    })
    
    state = {"topic": "Test Topic", "revision_count": 0, "hitl_revision_count": 0}
    result = planner_node(state)
    
    assert result["research_plan"] == "Mock Plan"
    assert result["search_queries"] == ["query1", "query2"]
    assert result["research_subtasks"] == ["subtask1"]

def test_critic_node_rejects(mock_llms):
    """Test critic node increments revision count and returns feedback."""
    mock_llms.set_structured_output("CriticOutput", {
        "feedback": "Needs more details",
        "approved": False
    })
    
    state = {"topic": "Test Topic", "draft_report": "Some draft", "revision_count": 1}
    result = critic_node(state)
    
    assert result["critic_feedback"] == "Needs more details"
    assert result["revision_count"] == 2

def test_critic_node_approves(mock_llms):
    """Test critic node approves and sets APPROVED flag."""
    mock_llms.set_structured_output("CriticOutput", {
        "feedback": "Great job",
        "approved": True
    })
    
    state = {"topic": "Test Topic", "draft_report": "Some draft", "revision_count": 1}
    result = critic_node(state)
    
    assert result["critic_feedback"] == "APPROVED"
    assert result["revision_count"] == 2
