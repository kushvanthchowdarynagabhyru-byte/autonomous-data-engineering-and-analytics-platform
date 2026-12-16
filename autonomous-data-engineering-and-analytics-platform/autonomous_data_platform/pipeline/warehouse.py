"""Storage layer: a SQLite data warehouse with a run history."""
import sqlite3
from contextlib import closing
from datetime import datetime
from pathlib import Path


def save(db_path: Path, table: str, df, quality_score: float) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as con, con:
        df.to_sql(table, con, if_exists="replace", index=False)
        con.execute(
            "CREATE TABLE IF NOT EXISTS _run_history "
            "(run_at TEXT, table_name TEXT, row_count INTEGER, quality_score REAL)"
        )
        con.execute(
            "INSERT INTO _run_history VALUES (?, ?, ?, ?)",
            (datetime.now().isoformat(timespec="seconds"), table, len(df), quality_score),
        )


def query(db_path: Path, sql: str) -> list:
    with closing(sqlite3.connect(db_path)) as con:
        return con.execute(sql).fetchall()
