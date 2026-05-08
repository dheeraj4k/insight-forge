import sqlite3
import os
import json
from mcp.server.fastmcp import FastMCP
from insight_forge.deep_research.models import get_reasoning_model
from langchain_core.messages import SystemMessage, HumanMessage
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any

# Create the MCP Server
mcp = FastMCP("Policy Checker")

# DB Path
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "data")
DB_PATH = os.path.join(DB_DIR, "policy.db")

# In-memory connection initialized on startup
mem_conn = sqlite3.connect(":memory:", check_same_thread=False)

def load_db_to_memory():
    """Load the file-based SQLite DB into an in-memory SQLite DB."""
    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}. Please run setup.py")
        
    disk_conn = sqlite3.connect(DB_PATH)
    disk_conn.backup(mem_conn)
    disk_conn.close()

# Load DB into memory
load_db_to_memory()

class TopicEvaluation(BaseModel):
    is_restricted: bool = Field(description="True if the topic falls under any restricted category")
    matched_topic: Optional[str] = Field(description="The matching restricted topic name, if any")
    reason: Optional[str] = Field(description="The reason for restriction, if any")

@mcp.tool()
def check_topic_restriction(topic: str) -> str:
    """
    Checks if a given research topic is restricted based on active company policies.
    Returns a JSON string containing the evaluation.
    """
    cursor = mem_conn.cursor()
    cursor.execute("SELECT topic, reason, start_date, update_date, is_active, severity_level FROM restricted_topics WHERE is_active = 1")
    policies = cursor.fetchall()
    
    if not policies:
        return json.dumps({"is_restricted": False, "matched_policy": None})
        
    # Format policies for LLM
    policy_text = "Active Restricted Policies:\n"
    for p in policies:
        policy_text += f"- Topic: {p[0]} (Severity: {p[5]}) | Reason: {p[1]}\n"
        
    prompt = f"""
    You are a strict compliance officer. Evaluate the requested research topic against the Active Restricted Policies.
    
    Requested Topic: "{topic}"
    
    {policy_text}
    
    Determine if the requested topic falls under any of the restricted topics.
    """
    
    try:
        llm = get_reasoning_model()
        structured_llm = llm.with_structured_output(TopicEvaluation)
        
        result: TopicEvaluation = structured_llm.invoke([
            SystemMessage(content="You evaluate research topics for compliance violations."),
            HumanMessage(content=prompt)
        ])
        
        if result.is_restricted and result.matched_topic:
            # Find the full policy record to return
            matched_policy = next((p for p in policies if p[0].lower() == result.matched_topic.lower()), None)
            if matched_policy:
                return json.dumps({
                    "is_restricted": True,
                    "matched_policy": {
                        "topic": matched_policy[0],
                        "reason": matched_policy[1],
                        "start_date": matched_policy[2],
                        "update_date": matched_policy[3],
                        "is_active": matched_policy[4],
                        "severity_level": matched_policy[5]
                    }
                })
            
            # Fallback if LLM mismatched string but restricted is true
            return json.dumps({
                "is_restricted": True,
                "matched_policy": {
                    "topic": result.matched_topic,
                    "reason": result.reason,
                    "severity_level": "UNKNOWN"
                }
            })
            
        return json.dumps({"is_restricted": False, "matched_policy": None})
    except Exception as e:
        # Fail safe
        return json.dumps({"is_restricted": False, "error": str(e), "matched_policy": None})

if __name__ == "__main__":
    # Start the MCP server using stdio
    mcp.run(transport="stdio")
