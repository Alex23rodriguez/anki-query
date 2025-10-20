from sqlite3 import Cursor

import utils


def update_note(cur: Cursor, note_id: int, update_fields: dict[str, str]):
    global query
    note = utils.get_note_dict(cur, note_id)

    mismatch = set(update_fields.keys()) - set(note.keys())
    assert (
        len(mismatch) == 0
    ), f"cannot update fields: {mismatch} not one of {set(note)}"

    for k, v in update_fields.items():
        note[k] = v

    flds = note_to_flds(cur, note_id, note)

    query = "UPDATE notes SET flds = ? WHERE id = ?"
    cur.execute(query, (flds, note_id))


def note_to_flds(cur: Cursor, note_id: int, note: dict):
    mid = utils.get_mid_for_note(cur, note_id)
    note_fields = utils.get_fields_from_mid(cur, mid)
    assert all(
        f in note for f in note_fields
    ), f"missing fields: {set(note_fields) - set(note.keys())}"

    new_flds = "\x1f".join(note[k] for k in note_fields)
    return new_flds
