import streamlit as st
import pandas as pd
from utils import load_csv_from_bytes
from agent import create_agent
from langchain_core.messages import HumanMessage


st.set_page_config(page_title="CSV Analysis Agent", layout="wide")

st.title("📊 CSV Analysis Agent")
st.markdown(
    """
Upload a CSV file and ask any question about it.
The agent will answer in natural language, show tables, and plots.
"""
)


# Upload CSV
uploaded_file = st.file_uploader("Upload your CSV file", type=["csv"])

if uploaded_file is not None:
    # Load CSV
    df = load_csv_from_bytes(uploaded_file.getvalue())
    st.success(f"CSV loaded successfully! ({df.shape[0]} rows, {df.shape[1]} columns)")

    # Optional preview
    if st.checkbox("Show CSV preview"):
        st.dataframe(df.head(10))

    
    # User question
    user_question = st.text_input("Ask a question about the CSV:")

    if st.button("Send") and user_question:
        
        # Build agent function
        
        agent_node = create_agent(df)

       
        # Initialize state
        state = {
            "messages": [HumanMessage(content=user_question)],
            "df": df,
            "tool_result": None,
            "llm_response": None,
        }

        # Execute agent
        state = agent_node(state)

        # Show LLM response
        llm_response = state.get("llm_response")
        if llm_response is not None and hasattr(llm_response, "content"):
            st.markdown(f"**Answer:** {llm_response.content}")

 
        # Show last tool result if exists
        tool_result = state.get("tool_result")
        if tool_result is not None:
            if isinstance(tool_result, bytes):
                st.image(tool_result)
            elif isinstance(tool_result, list) and len(tool_result) > 0 and isinstance(tool_result[0], dict):
                st.dataframe(pd.DataFrame(tool_result))

        st.success("✅ Analysis complete!")

else:
    st.info("Please upload a CSV file to start.")

