import utils

# %%

deck = utils.query_anki("""SELECT * FROM notes WHERE tags LIKE '%euskera%'""")

# %%
eus_cards = utils.deck_to_dicts(deck)

print(eus_cards[0])

# %%
clean_words = [utils.clean_html_regex(card["Word"]) for card in eus_cards]
clean_sentences = [utils.clean_html_regex(card["SentenceFull"]) for card in eus_cards]

# %%
with open("tmp.txt", "w") as file:
    file.writelines(f"{w}::{s}" for w, s in zip(clean_words, clean_sentences))
