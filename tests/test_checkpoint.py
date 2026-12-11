import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from src.core.checkpoint import Checkpoint, exclusive
from src.core.logger import event
from analysis.statistics import wilson, paired


class Persistence(unittest.TestCase):
    def test_reopen_and_isolation(self):
        with tempfile.TemporaryDirectory() as d:
            folder = Path(d)
            r = dict(phase="main", model="3B", bench="coin_flip", method="cot", id="1")
            db = Checkpoint(folder, "a")
            db.put(r, True)
            db.put(r)
            self.assertEqual(db.rows("main", True), [])
            with self.assertRaises(sqlite3.IntegrityError):
                db.put(r)
            db.close()
            db = Checkpoint(folder, "a")
            self.assertEqual(db.ids("main", "3B", "coin_flip", "cot"), {"1"})
            db.close()
            with self.assertRaises(ValueError):
                Checkpoint(folder, "b")

    def test_single_writer_and_log(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            with exclusive(p), self.assertRaises(sqlite3.OperationalError), exclusive(p):
                pass
            event(p, "test", n=3)
            self.assertEqual(json.loads((p/"events.jsonl").read_text())["n"], 3)

    def test_pair_on_intersection(self):
        v = paired({"a": False, "b": True}, {"a": True, "c": True})
        self.assertEqual((v["pairs"], v["gain_pp"], v["mcnemar_p"]), (1, 100, 1))
        self.assertEqual(wilson(0, 0), (None, None))
        self.assertLess(wilson(1, 2)[0], 50)
