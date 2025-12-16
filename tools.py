import pandas as pd
import io
import matplotlib.pyplot as plt

def describe_data(df: pd.DataFrame):
    """Returns basic info about CSV."""
    summary = {
        "rows": len(df),
        "cols": len(df.columns),
        "columns": list(df.columns),
        "dtypes": df.dtypes.astype(str).to_dict(),
        "head": df.head(5).to_dict(orient="records"),
    }
    numeric = df.select_dtypes(include=["number"]).columns.tolist()
    if numeric:
        summary["numeric_summary"] = df[numeric].describe().to_dict()
    else:
        summary["numeric_summary"] = {}
    return summary


def plot_column_histogram(df: pd.DataFrame, col: str, bins: int = 30):
    """Returns PNG bytes of histogram."""
    plt.figure(figsize=(6,4))
    df[col].dropna().hist(bins=bins)
    plt.title(f"Histogram: {col}")
    plt.tight_layout()
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    plt.close()
    buf.seek(0)
    return buf.getvalue()

def run_aggregation(df: pd.DataFrame, groupby_cols: list, agg_col: str, agg_func: str="sum"):
    """Performs groupby aggregation safely."""
    allowed_funcs = {"sum","mean","count","min","max","median"}
    if agg_func not in allowed_funcs:
        agg_func = "sum"
    grp = df.groupby(groupby_cols)[agg_col].agg(agg_func).reset_index()
    return grp.head(200).to_dict(orient="records")
