# Autonomous Data Engineering and Analytics Platform

Drop a data file into a folder. The platform ingests, cleans, scores, stores,
analyzes and reports on it with no manual steps.

## Run (Python 3.9 or newer)

    pip install -r requirements.txt
    python main.py --demo      # try it with sample sales data
    python main.py             # process files in data/inbox
    python main.py --watch     # run continuously
    python -m unittest discover -s tests -t .

Open the report from `output/reports/` in a browser.

## Flow

    data/inbox -> ingest -> quality score -> clean -> SQLite -> analytics -> HTML report

| Module | Job |
|---|---|
| pipeline/ingest.py | Reads CSV, XLSX, JSON |
| pipeline/quality.py | Completeness and uniqueness score |
| pipeline/clean.py | Names, types, duplicates, missing values |
| pipeline/warehouse.py | SQLite storage and run history |
| pipeline/analytics.py | Statistics, anomalies, correlations, trends |
| pipeline/report.py | HTML report |
| pipeline/agent.py | Autonomous orchestration and error handling |

Processed files move to `data/processed/`, broken ones to `data/failed/`.
A file with the same name as an earlier one replaces that table and report.

"Autonomous" here means rule-based automation; no AI model or API key is used.

## Possible extensions
Web dashboard, database or API sources, forecasting, LLM-written summaries.
