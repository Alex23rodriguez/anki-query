
import sqlite3
from collections import defaultdict
from functools import lru_cache
from pathlib import Path
from pprint import pprint

import polars as pl
from polars import col, lit


def connect_to_anki():
    global conn
    p = (
        Path(r"~/Library/Application Support/Anki2/User 1")
        / "collection.anki2"
    )
    assert p.exists()

    # open the database (read-only mode recommended for safety)
    conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    return conn


def query_anki(q):
    return pl.read_database(q, conn)

@lru_cache
def get_fields_from_name(model_name: str):
    notetypes = query_anki(f"SELECT id, name FROM notetypes")

    # NOTE: we dont compare the name in sql because Anki declares a weird collation sequence called unicase
    notetype_id = notetypes.filter(col("name") == model_name).select("id").item()

    return get_fields_from_id(notetype_id)

@lru_cache
def get_fields_from_id(notetype_id: int):
    field_df = query_anki(f"SELECT name FROM fields WHERE ntid = {notetype_id} ORDER BY ord")

    return list(field_df["name"])

def deck_to_dicts(deck):
    deck_notes = {}

    for row in deck.iter_rows(named=True):
        field_names = get_fields_from_id(row["mid"])
        fields = row["flds"].split("\x1f")
        note = {a: b for a, b in zip(field_names, fields)}

        deck_notes[row["id"]] = note

    return deck_notes

