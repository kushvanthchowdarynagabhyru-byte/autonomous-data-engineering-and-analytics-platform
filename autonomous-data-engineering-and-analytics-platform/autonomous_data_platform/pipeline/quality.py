"""Data quality scoring."""
import pandas as pd


def check(raw: pd.DataFrame) -> dict:
    """Score the raw data: share of cells present and share of rows unique."""
    completeness = 1 - raw.isna().sum().sum() / raw.size
    uniqueness = 1 - raw.duplicated().sum() / len(raw)
    return {
        "completeness": round(float(completeness) * 100, 1),
        "uniqueness": round(float(uniqueness) * 100, 1),
        "score": round(float(completeness + uniqueness) * 50, 1),
    }
