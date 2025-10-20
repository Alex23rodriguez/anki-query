import sqlite3
from pathlib import Path
from shutil import copyfile

import polars as pl

import write_utils


class Anki:
    def __init__(
        self, user, db_location: Path = Path("~/Library/Application Support/Anki2")
    ):
        self.basepath: Path = db_location.expanduser() / user

        self.db_path = self.basepath / "collection.anki2"
        self.media_path = self.basepath / "collection.media"
        self._media_db_path = self.basepath / "collection.media.db2"

        for path in [self.db_path, self.media_path, self._media_db_path]:
            assert path.exists(), f"{path} not found"

        self.conn = sqlite3.connect(f"file:{self.db_path}", uri=True)
        self.cur = self.conn.cursor()

        self._media_conn = sqlite3.connect(f"file:{self._media_db_path}", uri=True)
        self._media_cur = self._media_conn.cursor()

    def query(self, query: str):
        return self.cur.execute(query).fetchall()

    def pl_query(self, query: str):
        return pl.read_database(query, self.conn)

    def add_sound_to_note(
        self, note_id: int, audio_file: Path, field_name: str, overwrite=False
    ):
        assert audio_file.exists(), f"{audio_file} not found"

        dest = self.media_path / audio_file.name
        assert overwrite or not dest.exists(), f"{dest} already exists"

        # copy audio file
        copyfile(audio_file, dest)

        # update note
        write_utils.update_note(self.cur, note_id, {field_name: f"[sound:{dest.name}]"})

        # register media in media.db2
        self._media_cur.execute(
            "INSERT OR IGNORE INTO media (fname, deleted) VALUES (?, 0);", (dest.name,)
        )

    def delete_media(self, filename: str):
        media_file = self.media_path / filename
        assert media_file.exists(), f"{media_file} not found"
        assert media_file.is_file()

        media_file.unlink()

    def update_note(self, note_id: int, update_fields: dict[str, str]):
        write_utils.update_note(self.cur, note_id, update_fields)

    def close(self):
        self.conn.close()
        self._media_conn.close()
