import utils
from anki import Anki

anki = Anki("Test")
deck = anki.pl_query("SELECT id, mid, flds FROM notes")

for row in deck.iter_rows(named=True):
    note = utils.flds_to_dict(anki.conn, flds=row["flds"], mid=row["mid"])

    print(note["Word"])
    anki.update_note(
        row["id"],
        {
            key: utils.clean_html_regex(note[key])
            for key in [
                "Word",
                "SentenceFull",
                "SentencePartial",
                "Meaning",
            ]
        },
    )

anki.close()
