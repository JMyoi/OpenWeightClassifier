"""Download a small set of short Project Gutenberg books into ./books.

Usage: python3 get_books.py
"""
import time
import urllib.request
from pathlib import Path

# Project Gutenberg ID -> file name to save it as
BOOKS = {
    11: "alice_in_wonderland",
    43: "jekyll_and_hyde",
    35: "the_time_machine",
    5200: "metamorphosis",
    1952: "the_yellow_wallpaper",
    1934: "songs_of_innocence_and_experience",
    1321: "the_waste_land",
    1065: "the_raven",
    844: "importance_of_being_earnest",
    2542: "a_dolls_house",
    1513: "romeo_and_juliet",
    14474: "chemical_history_of_a_candle",
    30155: "relativity",
    14725: "treatise_on_light",
    1: "declaration_of_independence",
    23: "frederick_douglass",
    2376: "up_from_slavery",
    216: "tao_teh_king",
    2680: "meditations",
    5827: "problems_of_philosophy",
}

folder = Path(__file__).parent / "books"
folder.mkdir(exist_ok=True)

for book_id, name in BOOKS.items():
    path = folder / f"{name}.txt"
    if path.exists():
        print(f"already have {path.name}")
        continue

    url = f"https://www.gutenberg.org/cache/epub/{book_id}/pg{book_id}.txt"
    try:
        with urllib.request.urlopen(url, timeout=60) as response:
            path.write_bytes(response.read())
        print(f"downloaded {path.name}")
    except OSError as error:
        print(f"FAILED {path.name}: {error}")

    time.sleep(2)  # pause between downloads to be polite to the site
