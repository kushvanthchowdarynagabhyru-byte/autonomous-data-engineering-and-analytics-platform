"""Analytics: statistics, anomalies, correlations, trends and written insights."""
import numpy as np
import pandas as pd


def _numeric_columns(df: pd.DataFrame) -> list:
    return [
        c for c in df.select_dtypes("number").columns
        if not (c == "id" or c.endswith("_id"))
    ]


def analyze(df: pd.DataFrame) -> dict:
    numeric = _numeric_columns(df)
    insights = []

    summary = df[numeric].describe().T.round(2) if numeric else pd.DataFrame()

    # Anomalies: values far outside the interquartile range.
    anomalies = {}
    for col in numeric:
        q1, q3 = df[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        if iqr == 0:
            continue
        mask = (df[col] < q1 - 1.5 * iqr) | (df[col] > q3 + 1.5 * iqr)
        if mask.any():
            anomalies[col] = df.loc[mask, col].tolist()
            insights.append(f"'{col}' has {int(mask.sum())} unusual value(s)")

    # Strong correlations between numeric columns.
    if len(numeric) > 1:
        corr = df[numeric].corr()
        for i, a in enumerate(numeric):
            for b in numeric[i + 1:]:
                r = corr.loc[a, b]
                if abs(r) >= 0.7:
                    direction = "rise together" if r > 0 else "move in opposite directions"
                    insights.append(f"'{a}' and '{b}' {direction} (r = {r:.2f})")

    # Trend of each numeric column over the first date column.
    trends = {}
    date_cols = df.select_dtypes("datetime").columns
    if len(date_cols):
        for col in numeric:
            daily = df.groupby(date_cols[0])[col].sum().sort_index()
            if len(daily) < 3:
                continue
            days = (daily.index - daily.index[0]).days.to_numpy()
            slope = np.polyfit(days, daily.to_numpy(), 1)[0]
            change = slope * days[-1] / abs(daily.mean()) if daily.mean() else 0
            label = "rising" if change > 0.1 else "falling" if change < -0.1 else "stable"
            insights.append(f"Daily total of '{col}' is {label}")
            trends[col] = daily

    # Top category for each low-cardinality text column.
    for col in df.columns:
        if pd.api.types.is_string_dtype(df[col]) and 1 < df[col].nunique() <= 20:
            top = df[col].value_counts()
            insights.append(
                f"Most common '{col}' is '{top.index[0]}' ({top.iloc[0]} of {len(df)} rows)"
            )

    return {"summary": summary, "anomalies": anomalies, "trends": trends, "insights": insights}
