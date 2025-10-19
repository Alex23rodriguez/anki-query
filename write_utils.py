import polars as pl

import utils


def query_anki(conn, q):
    return pl.read_database(q, conn)


def update_note(conn, note_id: int, update_fields: dict[str, str]):
    note = utils.get_note_dict(conn, note_id)

    mismatch = set(update_fields.keys()) - set(note.keys())
    assert (
        len(mismatch) == 0
    ), f"cannot update fields: {mismatch} not one of {set(note)}"

    for k, v in update_fields.items():
        note[k] = v

    flds = note_to_flds(conn, note_id, note)

    conn.execute(f"UPDATE notes SET flds = '{flds}' WHERE id = {note_id}")


def note_to_flds(conn, note_id: int, note: dict):
    mid = utils.get_mid_for_note(conn, note_id)
    note_fields = utils.get_fields_from_mid(mid)
    assert all(
        f in note for f in note_fields
    ), f"missing fields: {set(note_fields) - set(note.keys())}"

    new_flds = "\x1f".join(note[k] for k in note_fields)
    return new_flds
