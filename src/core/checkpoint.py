from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile


def packed(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(packed(value).encode()).hexdigest()


def write_atomic(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
        try:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            os.unlink(f.name)
            raise
    os.replace(f.name, path)


@contextmanager
def exclusive(folder):
    # Operating-system SQLite locks are released even after an interrupted process.
    con = sqlite3.connect(folder/"writer.lock", timeout=0)
    try:
        con.execute("BEGIN EXCLUSIVE")
        yield
    finally:
        con.close()


class Checkpoint:
    def __init__(self, folder, signature):
        self.db = sqlite3.connect(folder/"checkpoint.sqlite3")
        self.db.execute("CREATE TABLE IF NOT EXISTS identity(hash TEXT PRIMARY KEY)")
        found = self.db.execute("SELECT hash FROM identity").fetchall()
        if found and found != [(signature,)]:
            self.db.close()
            raise ValueError("Checkpoint belongs to another configuration")
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO identity VALUES (?)", (signature,))
            self.db.execute("""CREATE TABLE IF NOT EXISTS samples(
                phase TEXT, model TEXT, bench TEXT, method TEXT, id TEXT, payload TEXT,
                PRIMARY KEY(phase,model,bench,method,id))""")
            self.db.execute("""CREATE TABLE IF NOT EXISTS failures(
                phase TEXT, model TEXT, bench TEXT, method TEXT, id TEXT, payload TEXT,
                PRIMARY KEY(phase,model,bench,method,id))""")

    def ids(self, phase, model, bench, method):
        return {x[0] for x in self.db.execute("SELECT id FROM samples WHERE phase=? AND model=? AND bench=? AND method=?",
                                              (phase, model, bench, method))}

    def put(self, row, failed=False):
        key = tuple(row[k] for k in ("phase", "model", "bench", "method", "id"))
        with self.db:
            if failed:
                self.db.execute("INSERT OR REPLACE INTO failures VALUES (?,?,?,?,?,?)",
                                (*key, packed(row)))
            else:
                self.db.execute("INSERT INTO samples VALUES (?,?,?,?,?,?)", (*key, packed(row)))
                self.db.execute(
                    "DELETE FROM failures WHERE phase=? AND model=? AND bench=? AND method=? AND id=?", key)

    def rows(self, phase, failed=False):
        table = "failures" if failed else "samples"
        return [json.loads(x[0]) for x in self.db.execute(f"SELECT payload FROM {table} WHERE phase=? ORDER BY model,bench,method,id", (phase,))]

    def close(self):
        self.db.close()
