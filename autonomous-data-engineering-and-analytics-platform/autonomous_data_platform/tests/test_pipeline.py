import tempfile
import unittest
from pathlib import Path

import pandas as pd

from pipeline import warehouse
from pipeline.agent import DataAgent
from pipeline.clean import clean


class PipelineTests(unittest.TestCase):
    def test_cleaning(self):
        raw = pd.DataFrame({
            "Unit Price": ["10", "20", None, "10"],
            "Zip": ["00501", "10001", "10001", "00501"],
        })
        df, _ = clean(raw)
        self.assertEqual(len(df), 3)  # duplicate removed
        self.assertEqual(df["unit_price"].tolist(), [10, 20, 15])
        self.assertEqual(df["zip"].iloc[0], "00501")

    def test_end_to_end_and_bad_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            agent = DataAgent(Path(tmp))
            (agent.inbox / "good.csv").write_text("day,sales\n2026-01-01,5\n2026-01-02,7\n2026-01-03,9\n")
            (agent.inbox / "bad.txt").write_text("not supported")
            with self.assertLogs("agent"):
                reports = agent.run_once()
            self.assertEqual(len(reports), 1)
            self.assertTrue(reports[0].exists())
            self.assertEqual(len(list(agent.failed.iterdir())), 1)
            self.assertEqual(warehouse.query(agent.db, "SELECT COUNT(*) FROM data_good"), [(3,)])


if __name__ == "__main__":
    unittest.main()
