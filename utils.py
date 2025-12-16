from typing import Dict
import pandas as pd
import io

# Load CSV from bytes

def load_csv_from_bytes(file_bytes: bytes) -> pd.DataFrame:
    """
    Converts uploaded file bytes to a pandas DataFrame.
    """
    return pd.read_csv(io.BytesIO(file_bytes))

# Create short CSV summary for LLM cause llms shouldn't see the whole dataset
def csv_summary_string(df: pd.DataFrame, max_cols: int = 10) -> str:
    """
    Returns a short human-readable description:
    "100 rows, 5 cols. Columns: col1, col2..."
    """
    cols = list(df.columns[:max_cols])
    more = f", +{len(df.columns)-max_cols} more" if len(df.columns) > max_cols else ""
    return f"{len(df)} rows, {len(df.columns)} cols. Columns: {', '.join(cols)}{more}"

# Small table preview for LLM
def small_head_markdown(df: pd.DataFrame, n: int = 5) -> str:
    """
    Returns markdown table of first n rows (for prompts if needed).
    """
    try:
        return df.head(n).to_markdown()
    except Exception: #some env don't support markdown well
        return df.head(n).to_csv(index=False).strip()


# Helper: first numeric column

def first_numeric_column(df: pd.DataFrame):
    numeric = df.select_dtypes(include=["number"]).columns.tolist()
    return numeric[0] if numeric else None
'''
it's useful when: the user asks for a plot, but doesn’t specify a column 
this way the system can safely pick a numeric column instead of crashing
'''