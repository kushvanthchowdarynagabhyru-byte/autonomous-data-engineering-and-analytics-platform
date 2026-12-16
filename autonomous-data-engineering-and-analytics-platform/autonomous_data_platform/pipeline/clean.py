"""Data engineering: automatic cleaning and type detection."""
import re
import warnings

import pandas as pd


def _snake_case(name: str) -> str:
    return re.sub(r"\W+", "_", str(name).strip().lower()).strip("_") or "column"


def _unique_names(names) -> list:
    used, result = set(), []
    for name in map(_snake_case, names):
        candidate, n = name, 2
        while candidate in used:
            candidate, n = f"{name}_{n}", n + 1
        used.add(candidate)
        result.append(candidate)
    return result


def _is_identifier(name: str) -> bool:
    return name == "id" or name.endswith("_id")


def _convert_type(series: pd.Series) -> pd.Series:
    """Turn a text column into numbers or dates if at least 90% of values fit."""
    if not pd.api.types.is_string_dtype(series):
        return series
    values = series.dropna().astype(str)
    if values.empty:
        return series
    # Keep codes with leading zeros (e.g. zip codes) as text.
    if values.str.match(r"^0\d").any():
        return series

    numbers = pd.to_numeric(series.astype("string").str.replace(",", ""), errors="coerce")
    if numbers.notna().sum() >= 0.9 * len(values):
        return numbers.astype(float)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        dates = pd.to_datetime(series, errors="coerce", format="mixed")
    if dates.notna().sum() >= 0.9 * len(values):
        return dates
    return series


def clean(df: pd.DataFrame):
    """Return (clean_df, log) where log lists every change made."""
    log = []
    df = df.copy()
    df.columns = _unique_names(df.columns)

    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]):
            df[col] = df[col].map(lambda v: v.strip() if isinstance(v, str) else v)
            df[col] = df[col].replace("", None)

    before = len(df)
    df = df.dropna(how="all").drop_duplicates().reset_index(drop=True)
    if before - len(df):
        log.append(f"Removed {before - len(df)} empty or duplicate rows")

    empty_cols = [c for c in df.columns if df[c].isna().all()]
    if empty_cols:
        df = df.drop(columns=empty_cols)
        log.append(f"Dropped empty columns: {', '.join(empty_cols)}")

    for col in df.columns:
        if _is_identifier(col):
            continue

        converted = _convert_type(df[col])
        if converted.dtype != df[col].dtype:
            lost = int(converted.isna().sum() - df[col].isna().sum())
            df[col] = converted
            log.append(f"Converted '{col}' to {converted.dtype}")
            if lost:
                log.append(f"'{col}': {lost} unreadable values treated as missing")

        missing = int(df[col].isna().sum())
        if not missing or pd.api.types.is_datetime64_any_dtype(df[col]):
            continue
        if pd.api.types.is_numeric_dtype(df[col]):
            fill, how = df[col].median(), "median"
        else:
            fill, how = "Unknown", "'Unknown'"
        df[col] = df[col].fillna(fill)
        log.append(f"Filled {missing} missing values in '{col}' with {how}")

    return df, log
