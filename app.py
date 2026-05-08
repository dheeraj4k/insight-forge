import streamlit as st
import os
import sys

sys.path.append(os.path.join(os.path.dirname(__file__), "src")) if "src" not in sys.path else None

from insight_forge.config import settings
from insight_forge.logger import get_logger
import structlog
import uuid
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from insight_forge.deep_research.graph import graph_builder

logger = get_logger(__name__)

# Setup in-memory sqlite checkpointer
if "checkpointer" not in st.session_state:
    conn = sqlite3.connect(":memory:", check_same_thread=False)
    st.session_state.sqlite_conn = conn  # keep reference open
    st.session_state.checkpointer = SqliteSaver(conn)
    st.session_state.graph = graph_builder.compile(
        checkpointer=st.session_state.checkpointer,
        interrupt_before=["hitl_checkpoint"]
    )
    st.session_state.thread_id = str(uuid.uuid4())

# Bind the thread_id to all logs for this request
structlog.contextvars.bind_contextvars(thread_id=st.session_state.thread_id)

st.set_page_config(page_title="Deep Research Analyst", layout="wide")

st.title("AI Deep Research Analyst")

# Allow API Key input if not in environment
gemini_key = st.sidebar.text_input("Gemini API Key", type="password", value=os.environ.get("GOOGLE_API_KEY", ""))
if gemini_key:
    os.environ["GOOGLE_API_KEY"] = gemini_key

# Display the workflow graph in the sidebar
st.sidebar.subheader("Workflow DAG")
try:
    graph_png = st.session_state.graph.get_graph().draw_mermaid_png()
    st.sidebar.image(graph_png)
except Exception as e:
    st.sidebar.error("Could not render graph.")

st.header("1. Input Parameters")
col1, col2 = st.columns(2)
with col1:
    topic = st.text_input("Topic (e.g., 'Market for Solar in Bengaluru')", "Market for Solar in Bengaluru")
    depth = st.selectbox("Depth", ["Basic", "Standard", "Deep Dive", "Comprehensive"])
with col2:
    audience = st.text_input("Target Audience", "Investors")
    focus_areas = st.text_input("Focus Areas (comma separated)", "Policy, Economics, Competition")

if st.button("Generate Research Plan"):
    if not gemini_key:
        st.error("Please provide Gemini API Key.")
    else:
        st.session_state.thread_id = str(uuid.uuid4()) # Start new thread
        config = {"configurable": {"thread_id": st.session_state.thread_id}}
        initial_state = {
            "topic": topic,
            "depth": depth,
            "target_audience": audience,
            "focus_areas": [x.strip() for x in focus_areas.split(",")] if focus_areas else []
        }
        
        with st.spinner("Generating Plan..."):
            for event in st.session_state.graph.stream(initial_state, config):
                pass
            st.success("Plan generated! Waiting for approval.")

# Check state
config = {"configurable": {"thread_id": st.session_state.thread_id}}
current_state = st.session_state.graph.get_state(config)

if current_state and current_state.next:
    if "hitl_checkpoint" in current_state.next:
        st.header("2. Plan Approval (Human-in-the-Loop)")
        st.info("The planner has created a research plan and search queries. Please review below.")
        
        st.markdown("### Research Plan")
        st.markdown(current_state.values.get("research_plan", ""))
        
        st.markdown("### Search Queries")
        st.write(current_state.values.get("search_queries", []))
        
        hitl_revisions = current_state.values.get("hitl_revision_count", 0)
        st.write(f"**Revisions:** {hitl_revisions} / 3")
        
        feedback = st.text_area("Feedback/Modifications (Required if rejecting)")
        
        col_btn1, col_btn2 = st.columns(2)
        
        with col_btn1:
            if st.button("Approve Plan & Continue Research", type="primary"):
                with st.spinner("Conducting Research & Generating Report (This may take a few minutes)..."):
                    # Use update_state for interrupted graphs
                    st.session_state.graph.update_state(config, {"plan_approved": True})
                    for event in st.session_state.graph.stream(None, config):
                        pass
                    st.rerun()
                    
        with col_btn2:
            if hitl_revisions >= 3:
                st.warning("Max revisions reached. You must approve to continue.")
            else:
                if st.button("Reject & Re-plan"):
                    if not feedback.strip():
                        st.error("Please provide feedback to reject the plan.")
                    else:
                        with st.spinner("Re-planning based on feedback..."):
                            st.session_state.graph.update_state(config, {
                                "plan_approved": False, 
                                "human_feedback": feedback,
                                "hitl_revision_count": hitl_revisions + 1
                            })
                            for event in st.session_state.graph.stream(None, config):
                                pass
                            st.rerun()

if current_state and not current_state.next:
    # Check if graph ended due to policy rejection
    if current_state.values.get("policy_rejection"):
        st.header("❌ Research Request Rejected")
        st.error(current_state.values["policy_rejection"])
    elif "final_report" in current_state.values:
        st.header("3. Final Research Report")
        st.markdown(current_state.values["final_report"])
        
        st.download_button(
            label="Download Markdown Report",
            data=current_state.values["final_report"],
            file_name=f"research_report_{topic.replace(' ', '_').lower()}.md",
            mime="text/markdown"
        )
