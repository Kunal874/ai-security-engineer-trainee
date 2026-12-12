import argparse
import json
import sqlite3
from contextlib import closing
from urllib.parse import urlencode
from urllib.request import urlopen

parser = argparse.ArgumentParser(description="Fetch Open Library books and display them from SQLite.")
parser.add_argument("title", nargs="?", default="Pride and Prejudice")
parser.add_argument("--db", default="books.sqlite3")
parser.add_argument("--endpoint", help="Override the full request URL for testing.")
args = parser.parse_args()

query = urlencode({
    "title": args.title,
    "fields": "key,title,author_name,first_publish_year",
    "limit": 10,
})
url = args.endpoint or f"https://openlibrary.org/search.json?{query}"

try:
    with urlopen(url, timeout=20) as response:
        documents = json.load(response)["docs"]
    rows = [
        (
            book["key"].removeprefix("/works/"),
            book["title"],
            ", ".join(book.get("author_name") or []) or None,
            book.get("first_publish_year"),
        )
        for book in documents
    ]
    with closing(sqlite3.connect(args.db)) as db:
        with db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS books (
                    work_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    author TEXT,
                    publication_year INTEGER
                )
            """)
            db.executemany("""
                INSERT INTO books VALUES (?, ?, ?, ?)
                ON CONFLICT(work_id) DO UPDATE SET
                    title = excluded.title,
                    author = excluded.author,
                    publication_year = excluded.publication_year
            """, rows)
        for work_id, *_ in rows:
            title, author, year = db.execute("""
                SELECT title, author, publication_year FROM books WHERE work_id = ?
            """, (work_id,)).fetchone()
            print(f"{title} | {author or 'Unknown author'} | {year or 'Unknown year'}")
    if not rows:
        print("No books matched.")
except (OSError, ValueError, KeyError, TypeError, sqlite3.Error) as error:
    parser.exit(1, f"Book import failed: {error}\n")
