from pathlib import Path

import polars as pl

p = (
    Path(r"/Users/alejandro.rodriguez/Library/Application Support/Anki2/User 1")
    / "collection.anki2"
)
assert p.exists()

# %%

def query_anki(q):
    return pl.read_database(q, conn)

# %%
import sqlite3

# open the database (read-only mode recommended for safety)
conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)

# %%
query_anki("SELECT id, flds FROM notes LIMIT 5;")

# %%

conn.close()
