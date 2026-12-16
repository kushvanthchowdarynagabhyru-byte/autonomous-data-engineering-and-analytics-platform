"""Reporting: build a self-contained HTML report."""
from html import escape
from pathlib import Path

PAGE = """<!doctype html>
<html><head><meta charset="utf-8"><title>{title}</title>
<style>
body{{font-family:system-ui,sans-serif;max-width:860px;margin:32px auto;padding:0 16px;color:#222}}
table{{border-collapse:collapse;width:100%}}
td,th{{border:1px solid #ddd;padding:6px 10px;text-align:right}}
svg{{width:100%;background:#f7f9fc}}
</style></head><body>
<h1>{title}</h1>
<p><b>Rows:</b> {rows} &nbsp; <b>Quality score:</b> {score}/100
(completeness {completeness}%, uniqueness {uniqueness}%)</p>
<h2>Insights</h2><ul>{insights}</ul>
<h2>Cleaning actions</h2><ul>{log}</ul>
<h2>Summary statistics</h2>{summary}
{charts}
</body></html>"""


def _items(lines) -> str:
    return "".join(f"<li>{escape(line)}</li>" for line in lines) or "<li>None</li>"


def _line_chart(name: str, series) -> str:
    low, high = series.min(), series.max()
    span = (high - low) or 1
    start, end = series.index[0], series.index[-1]
    days = (end - start).days or 1
    points = " ".join(
        f"{10 + 780 * (date - start).days / days:.1f},{190 - 180 * (v - low) / span:.1f}"
        for date, v in series.items()
    )
    return (
        f"<h3>{escape(name)} over time</h3>"
        f'<svg viewBox="0 0 800 200"><polyline fill="none" stroke="#2563eb" '
        f'stroke-width="2" points="{points}"/></svg>'
        f"<small>{start:%Y-%m-%d} to {end:%Y-%m-%d} | min {low:,.2f}, max {high:,.2f}</small>"
    )


def build(path: Path, title: str, rows: int, quality: dict, log: list, results: dict) -> None:
    summary = results["summary"]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        PAGE.format(
            title=escape(title),
            rows=rows,
            insights=_items(results["insights"]),
            log=_items(log),
            summary=summary.to_html(border=0) if not summary.empty else "<p>No numeric columns</p>",
            charts="".join(_line_chart(k, v) for k, v in results["trends"].items()),
            **quality,
        ),
        encoding="utf-8",
    )
