"""The autonomous agent: finds new files and runs the whole pipeline on them."""
import logging
import shutil
import time
from datetime import datetime
from pathlib import Path

from . import analytics, clean, ingest, quality, report, warehouse

log = logging.getLogger("agent")


class DataAgent:
    def __init__(self, base_dir: Path):
        self.inbox = base_dir / "data" / "inbox"
        self.processed = base_dir / "data" / "processed"
        self.failed = base_dir / "data" / "failed"
        self.reports = base_dir / "output" / "reports"
        self.db = base_dir / "output" / "warehouse.db"
        for folder in (self.inbox, self.processed, self.failed, self.reports):
            folder.mkdir(parents=True, exist_ok=True)

    def process(self, path: Path) -> Path:
        raw = ingest.load(path)
        scores = quality.check(raw)
        df, actions = clean.clean(raw)
        # Prefix keeps user files from colliding with internal tables.
        table = "data_" + clean._snake_case(path.stem)
        warehouse.save(self.db, table, df, scores["score"])
        results = analytics.analyze(df)
        out = self.reports / f"{path.stem}_report.html"
        report.build(out, f"Report: {path.name}", len(df), scores, actions, results)
        return out

    def _move(self, path: Path, folder: Path) -> None:
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        shutil.move(path, folder / f"{stamp}_{path.name}")

    def run_once(self) -> list:
        reports = []
        for path in sorted(self.inbox.iterdir()):
            if not path.is_file() or path.name.startswith("."):
                continue
            log.info("Processing %s", path.name)
            try:
                out = self.process(path)
            except Exception:
                # One bad file must not stop the agent.
                log.exception("Failed: %s", path.name)
                self._move(path, self.failed)
                continue
            self._move(path, self.processed)
            log.info("Report ready: %s", out)
            reports.append(out)
        return reports

    def watch(self, interval: int = 5) -> None:
        log.info("Watching %s (Ctrl+C to stop)", self.inbox)
        while True:
            self.run_once()
            time.sleep(interval)
