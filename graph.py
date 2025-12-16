from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from typing import Dict, Any, Tuple
from agent import create_agent
from tools import describe_data, plot_column_histogram, run_aggregation
import pandas as pd

TOOLS = [describe_data, plot_column_histogram, run_aggregation]

def should_continue(state: Dict[str, Any]) -> str:
    """
    Determines whether the conversation continues or ends.
    Checks the last LLM message for "finished" keywords.
    """
    messages = state.get("messages", [])
    if not messages:
        return "continue"

    last_msg = messages[-1].content.lower()
    if any(word in last_msg for word in ["finished", "done", "no further questions"]):
        return "end"
    return "continue"

def build_graph(df: pd.DataFrame) -> Tuple[StateGraph, Dict[str, Any]]:
    """
    Returns a LangGraph StateGraph with:
      - Agent node
      - Tool node
      - Conditional edges
      - Initial state
    """
    # Initial state
    state = {
        "messages": [],
        "df": df,
        "tool_result": None,
        "llm_response": None,
    }

    # Create the graph object
    graph = StateGraph(dict)

    # Agent node
    agent_node = create_agent(df)
    graph.add_node("agent", agent_node)

    # Tool node
    tool_node = ToolNode(TOOLS)
    graph.add_node("tools", tool_node)

    # Entry point
    graph.set_entry_point("agent")

    # Edges
    graph.add_edge("agent", "tools")

    # Conditional edges back to agent or END
    graph.add_conditional_edges(
        "tools",
        should_continue,
        {
            "continue": "agent",
            "end": END,
        },
    )

    return graph, state
