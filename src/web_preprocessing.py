import pandas as pd
import networkx as nx
import pickle
from io import StringIO
from typing import Union, Dict, Any


REQUIRED_COLUMNS = ["date", "category", "amount"]
OPTIONAL_COLUMNS = ["time", "merchant", "payment type", "payment_type", "mood"]


def load_data(file_input: Union[str, bytes, StringIO]) -> pd.DataFrame:
    """
    Load CSV data from:
    - local file path
    - uploaded Streamlit file object
    - file-like object
    """
    try:
        df = pd.read_csv(file_input)
        return df
    except Exception as e:
        raise ValueError(f"Failed to read CSV file: {e}")


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean column names:
    - strip spaces
    - lowercase
    - normalize underscores
    """
    df = df.copy()
    df.columns = (
        df.columns.astype(str)
        .str.strip()
        .str.lower()
        .str.replace("_", " ", regex=False)
    )
    return df


def validate_columns(df: pd.DataFrame) -> None:
    """
    Check whether required columns exist.
    """
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        raise ValueError(
            f"Missing required columns: {missing}. "
            f"CSV must contain at least {REQUIRED_COLUMNS}"
        )


def clean_category_values(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardize category values and fix common misspellings.
    """
    df = df.copy()
    df["category"] = df["category"].astype(str).str.strip().str.lower()

    df["category"] = df["category"].replace({
        "restuarant": "restaurant",
        "coffe": "coffee",
        "groceries ": "groceries",
        " market": "market",
    })

    return df


def clean_amount_column(df: pd.DataFrame) -> pd.DataFrame:
    """
    Convert amount column to numeric safely.
    """
    df = df.copy()
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    return df


def parse_date_and_time(df: pd.DataFrame) -> pd.DataFrame:
    """
    Parse date and time columns.
    If time column exists, combine date + time for proper ordering.
    Otherwise use only date.
    """
    df = df.copy()

    df["date"] = pd.to_datetime(df["date"], errors="coerce")

    if "time" in df.columns:
        df["time"] = df["time"].astype(str).str.strip()
        combined = df["date"].dt.strftime("%Y-%m-%d") + " " + df["time"]
        df["datetime"] = pd.to_datetime(combined, errors="coerce")
    else:
        df["datetime"] = df["date"]

    return df


def drop_invalid_rows(df: pd.DataFrame) -> pd.DataFrame:
    """
    Remove rows missing important fields.
    """
    df = df.copy()
    df = df.dropna(subset=["category", "amount", "date", "datetime"])
    df = df[df["category"] != ""]
    return df


def sort_transactions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Sort transactions in chronological order.
    """
    df = df.copy()
    df = df.sort_values(by="datetime").reset_index(drop=True)
    return df


def create_transitions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create category-to-category transitions from consecutive rows.
    Ignores self-transitions.
    """
    transitions = []

    for i in range(len(df) - 1):
        source = df.loc[i, "category"]
        target = df.loc[i + 1, "category"]

        if source != target:
            transitions.append((source, target))

    edge_df = pd.DataFrame(transitions, columns=["source", "target"])

    if edge_df.empty:
        return pd.DataFrame(columns=["source", "target", "weight"])

    edge_df = (
        edge_df.groupby(["source", "target"])
        .size()
        .reset_index(name="weight")
        .sort_values(by="weight", ascending=False)
        .reset_index(drop=True)
    )

    return edge_df


def build_graph(edge_df: pd.DataFrame) -> nx.DiGraph:
    """
    Build directed weighted graph from edge list.
    """
    G = nx.DiGraph()

    for _, row in edge_df.iterrows():
        G.add_edge(row["source"], row["target"], weight=row["weight"])

    return G


def get_graph_summary(df: pd.DataFrame, edge_df: pd.DataFrame, G: nx.DiGraph) -> Dict[str, Any]:
    """
    Return summary stats for website display.
    """
    summary = {
        "total_transactions": int(len(df)),
        "total_categories": int(df["category"].nunique()) if "category" in df.columns else 0,
        "total_nodes": int(G.number_of_nodes()),
        "total_edges": int(G.number_of_edges()),
        "top_categories": (
            df["category"].value_counts().head(5).to_dict()
            if "category" in df.columns else {}
        ),
        "top_transitions": (
            edge_df.head(10).to_dict(orient="records")
            if not edge_df.empty else []
        ),
    }
    return summary


def process_uploaded_data(file_input: Union[str, bytes, StringIO]) -> Dict[str, Any]:
    """
    Full preprocessing pipeline for website use.
    Returns cleaned dataframe, edge list, graph, and summary.
    """
    df = load_data(file_input)
    df = standardize_column_names(df)
    validate_columns(df)
    df = clean_category_values(df)
    df = clean_amount_column(df)
    df = parse_date_and_time(df)
    df = drop_invalid_rows(df)
    df = sort_transactions(df)

    edge_df = create_transitions(df)
    G = build_graph(edge_df)
    summary = get_graph_summary(df, edge_df, G)

    return {
        "cleaned_df": df,
        "edge_df": edge_df,
        "graph": G,
        "summary": summary,
    }


def save_outputs(
    cleaned_df: pd.DataFrame,
    edge_df: pd.DataFrame,
    G: nx.DiGraph,
    cleaned_path: str = "data/cleaned_budget_data.csv",
    edge_path: str = "data/edge_list.csv",
    graph_path: str = "data/graph.gpickle",
) -> None:
    """
    Save outputs for reuse.
    """
    cleaned_df.to_csv(cleaned_path, index=False)
    edge_df.to_csv(edge_path, index=False)

    with open(graph_path, "wb") as f:
        pickle.dump(G, f)