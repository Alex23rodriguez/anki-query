from pprint import pprint

import polars as pl

import utils

# %%
pl.Config().set_tbl_cols(20).set_tbl_rows(50).set_tbl_width_chars(
    200
).set_fmt_str_lengths(30)

# %%

utils.connect_to_anki()

# %%
tables = utils.query_anki("SELECT name, type FROM sqlite_master")
tables["name"]

# %%
notes_schema = utils.query_anki("SELECT * FROM notes LIMIT 1").schema
pprint(notes_schema)
