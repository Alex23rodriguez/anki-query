import html
import re
import sqlite3
from functools import lru_cache
from pathlib import Path
from sqlite3 import Cursor

import polars as pl
from polars import col


def query_anki(conn, q):
    return pl.read_database(q, conn)


@lru_cache
def get_fields_from_name(conn, model_name: str):
    notetypes = query_anki(conn, f"SELECT id, name FROM notetypes")

    # NOTE: we dont compare the name in sql because Anki declares a weird collation sequence called unicase
    notetype_id = notetypes.filter(col("name") == model_name).select("id").item()

    return get_fields_from_mid(conn, notetype_id)


@lru_cache
def get_fields_from_mid(conn, notetype_id: int) -> list[str]:
    field_df = query_anki(
        conn, f"SELECT name FROM fields WHERE ntid = {notetype_id} ORDER BY ord"
    )

    assert not field_df.is_empty(), f"fields for model {notetype_id} not found"

    return list(field_df["name"])


def flds_to_dict(conn, flds, mid):
    field_names = get_fields_from_mid(conn, mid)
    fields = flds.split("\x1f")

    note = {a: b for a, b in zip(field_names, fields)}
    return note


def deck_to_dicts(conn, deck):
    deck_notes = []

    for row in deck.iter_rows(named=True):
        note = flds_to_dict(conn, row["flds"], row["mid"])
        note["_id"] = row["id"]

        deck_notes.append(note)

    return deck_notes


@lru_cache
def get_mid_for_note(conn, note_id):
    res = conn.execute("SELECT mid FROM notes WHERE id=?", (note_id,)).fetchone()
    return res[0]


def get_note_dict(cur: Cursor, note_id: int) -> dict[str, str]:
    res = cur.execute("SELECT flds, mid FROM notes WHERE id=?", (note_id,)).fetchone()

    assert res is not None, f"note with id {note_id} not found"
    flds, mid = res
    note = flds_to_dict(cur, flds, mid)

    return note


def is_clean(text: str):
    return all(letter.lower() in " -abcdefghijklmnopqrstuvwxyz" for letter in text)


def clean_html_regex(raw_text):
    text = re.sub(r"<[^>]+>", "", raw_text)  # remove tags
    text = html.unescape(text)  # decode HTML entities
    text = text.replace("\n", " ").replace("\xa0", " ").replace("(?)", "")
    return text.strip()
