import html
import re
import sqlite3
from functools import lru_cache
from pathlib import Path

import polars as pl
from polars import col


def connect_to_anki():
    p = (
        Path(r"~/Library/Application Support/Anki2/User 1").expanduser()
        / "collection.anki2"
    )
    assert p.exists(), "Database not found"

    # open the database (read-only mode recommended for safety)
    _conn = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
    return _conn


def close_connection():
    global _conn
    _conn.close()


_conn = connect_to_anki()


def query_anki(q):
    global _conn
    return pl.read_database(q, _conn)


@lru_cache
def get_fields_from_name(model_name: str):
    notetypes = query_anki(f"SELECT id, name FROM notetypes")

    # NOTE: we dont compare the name in sql because Anki declares a weird collation sequence called unicase
    notetype_id = notetypes.filter(col("name") == model_name).select("id").item()

    return get_fields_from_mid(notetype_id)


@lru_cache
def get_fields_from_mid(notetype_id: int) -> list[str]:
    field_df = query_anki(
        f"SELECT name FROM fields WHERE ntid = {notetype_id} ORDER BY ord"
    )

    assert not field_df.is_empty(), f"fields for model {notetype_id} not found"

    return list(field_df["name"])


def flds_to_dict(flds, mid):
    field_names = get_fields_from_mid(mid)
    fields = flds.split("\x1f")

    note = {a: b for a, b in zip(field_names, fields)}
    return note


def deck_to_dicts(deck):
    deck_notes = []

    for row in deck.iter_rows(named=True):
        note = flds_to_dict(row["flds"], row["mid"])
        note["_id"] = row["id"]

        deck_notes.append(note)

    return deck_notes


@lru_cache
def get_mid_for_note(conn, note_id):
    res = conn.execute(f"SELECT mid FROM notes WHERE id={note_id}").fetchone()
    return res[0]


def get_note_dict(conn: sqlite3.Connection, note_id: int) -> dict[str, str]:
    res = conn.execute(f"SELECT flds, mid FROM notes WHERE id={note_id}").fetchone()

    assert res is not None, f"note with id {note_id} not found"
    flds, mid = res
    note = flds_to_dict(flds, mid)

    return note


def is_clean(text: str):
    return all(letter.lower() in " -abcdefghijklmnopqrstuvwxyz" for letter in text)


def clean_html_regex(raw_text):
    text = re.sub(r"<[^>]+>", "", raw_text)  # remove tags
    text = html.unescape(text)  # decode HTML entities
    text = text.replace("\n", " ").replace("\xa0", " ").replace("(?)", "")
    return text.strip()
