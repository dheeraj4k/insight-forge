import sys
import os
import json
import asyncio
from typing import Dict, Any, Optional
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from insight_forge.logger import get_logger

logger = get_logger(__name__)

# Path to the MCP Server script
SERVER_SCRIPT = os.path.join(os.path.dirname(__file__), "mcp_server.py")

async def check_policy_async(topic: str) -> Dict[str, Any]:
    """
    Connects to the local MCP Server via stdio and invokes the check_topic_restriction tool.
    """
    env = os.environ.copy()
    # Ensure 'src' is in PYTHONPATH for the subprocess
    src_dir = os.path.dirname(os.path.dirname(__file__))
    env["PYTHONPATH"] = src_dir + (os.pathsep + env["PYTHONPATH"] if "PYTHONPATH" in env else "")
    
    # Create server parameters for stdio connection
    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "insight_forge.mcp_server"],
        env=env
    )

    try:
        logger.info("mcp_client_connecting")
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize the connection
                await session.initialize()
                
                # Call the tool exposed by the server
                logger.info("mcp_client_calling_tool", tool="check_topic_restriction", topic=topic)
                result = await session.call_tool("check_topic_restriction", arguments={"topic": topic})
                
                # Parse the returned text (MCP returns a list of TextContent objects)
                if result.content and len(result.content) > 0:
                    json_str = result.content[0].text
                    return json.loads(json_str)
                else:
                    return {"is_restricted": False, "error": "Empty response from MCP tool"}
                    
    except Exception as e:
        logger.error("mcp_client_error", error=str(e))
        return {"is_restricted": False, "error": str(e)}

def check_policy_sync(topic: str) -> Dict[str, Any]:
    """
    Synchronous wrapper for LangGraph nodes.
    """
    return asyncio.run(check_policy_async(topic))
