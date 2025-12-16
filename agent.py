from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage #rules, user input, model output
from langchain_core.tools import tool
from tools import describe_data, plot_column_histogram, run_aggregation
from typing import Dict, Any
import pandas as pd
from dotenv import load_dotenv
import os


# Load .env file
load_dotenv()

# Fetch API key from environment
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found in environment variables. Add it to your .env file.")

# Load Gemini model
def load_model():
    return ChatGoogleGenerativeAI(
        model="models/gemini-2.5-flash",
        temperature=0.3,
        api_key=os.getenv("GEMINI_API_KEY"),
    )
#Binding tools enables the LLM to return structured tool calls instead of plain text, which allows LangGraph’s ToolNode to execute them.
# SYSTEM PROMPT FOR THE AGENT
SYSTEM_PROMPT = """
You are a Data Analysis AI Agent.

Your job:
- Understand the user's question about the CSV.
- Think step-by-step.
- If needed, call one of the tools:
    • describe_data
    • plot_column_histogram
    • run_aggregation
- After a tool returns results, explain them clearly in natural language.

Rules:
- NEVER invent columns.
- NEVER assume data types — check using tools.
- Only call tools when necessary.
- If a tool returns a plot (bytes), describe the plot in words.
- If user asks for a plot, call the plotting tool.
- If user asks a question requiring calculations, use aggregation or describe_data.
- Do NOT expose or show Python code to the user.
"""


#create_agent closes over the DataFrame and returns a node function that can operate on the shared graph state.
def create_agent(df: pd.DataFrame): #this is a factory function that builds and returns an agent_node function. This is required by LangGraph, where each node in the graph must be a callable function that receives and returns a state.”
    """
    Returns a function (agent node) for Streamlit.
    This agent can now execute tools and save results in state.
    """
    model = load_model()

#agent_node is the actual function executed by LangGraph. It takes the current state, builds the conversation context, invokes the LLM, and returns an updated state.
    def agent_node(state: dict) -> dict:
        messages = state["messages"] #memory 
        full_msgs = [SystemMessage(content=SYSTEM_PROMPT)] #system rules always come first then full conversation history
        full_msgs.extend(messages)

        # Run describe_data if no tool_result yet
        if state.get("tool_result") is None: #gives the LLM context about the dataset, Prevents “I need more information” answers, makes responses like the one for the question “What is this CSV about?”
            from tools import describe_data
            tool_result = describe_data(df)
            state["tool_result"] = tool_result #where the PNG bytes are stored
            # feed result back to LLM
            full_msgs.append(AIMessage(content=f"Tool result received: {tool_result}")) #This teaches the model: What the data looks like, What columns exist, What types exist
 
        llm_response = model.invoke(full_msgs) #llm may answer directly or generate a tool call()

        return {
            "messages": messages + [llm_response],
            "df": df,
            "tool_result": None,  # clear after feeding, keeps loop clean
            "llm_response": llm_response,
        } #this is the updated state that will be passed to the next node in the graph

    return agent_node
'''
Each node in LangGraph must return the full updated state.
This allows the graph to remain stateless internally while state flows between nodes.
'''
'''The agent does not execute code directly. 
Instead, it emits structured tool calls that are executed by
LangGraph’s ToolNode, which separates reasoning from execution and improves safety and modularity.
  '''