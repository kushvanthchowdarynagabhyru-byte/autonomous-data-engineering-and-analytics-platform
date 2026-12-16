"""Entry point.

python main.py --demo    create sample data and process it
python main.py           process everything in data/inbox
python main.py --watch   keep running and process new files automatically
"""
import argparse
import logging
import random
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from pipeline.agent import DataAgent


def make_sample(path: Path) -> None:
    """Sales data with deliberate problems for the platform to fix."""
    rng = random.Random(42)
    rows = []
    for i in range(300):
        units = rng.randint(1, 20) + i // 30
        rows.append({
            "Order ID": 1000 + i,
            "Order Date": (date(2026, 1, 1) + timedelta(days=i // 3)).isoformat(),
            "Region": rng.choice(["North", "South", "East", "West"]),
            "Units": units,
            "Revenue": round(units * rng.uniform(45, 55), 2),
        })
    rows[10]["Region"] = None
    rows[20]["Units"] = None
    rows[30]["Revenue"] = 25000  # anomaly
    rows += rows[:5]             # duplicates
    pd.DataFrame(rows).to_csv(path, index=False)


def main() -> None:
    parser = argparse.ArgumentParser(description="Autonomous data platform")
    parser.add_argument("--demo", action="store_true", help="create and process sample data")
    parser.add_argument("--watch", action="store_true", help="watch the inbox continuously")
    parser.add_argument("--interval", type=int, default=5, help="seconds between checks")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    agent = DataAgent(Path(__file__).resolve().parent)

    if args.demo:
        make_sample(agent.inbox / "sales.csv")
    if args.watch:
        try:
            agent.watch(args.interval)
        except KeyboardInterrupt:
            print("Stopped.")
    elif not agent.run_once():
        print(f"No reports created. Put a CSV, XLSX or JSON file in {agent.inbox}")


if __name__ == "__main__":
    main()
