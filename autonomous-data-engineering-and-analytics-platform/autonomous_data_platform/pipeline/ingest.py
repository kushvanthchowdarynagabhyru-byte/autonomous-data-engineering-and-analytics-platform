"""Data ingestion: read CSV, Excel or JSON files into a DataFrame."""
from pathlib import Path

import pandas as pd

READERS = {
    ".csv": pd.read_csv,
    ".json": pd.read_json,
    ".xlsx": pd.read_excel,
}


def load(path: Path) -> pd.DataFrame:
    reader = READERS.get(path.suffix.lower())
    if reader is None:
        raise ValueError(f"Unsupported file type: {path.suffix}")
    df = reader(path)
    if df.empty:
        raise ValueError("File contains no data rows")
    return df
