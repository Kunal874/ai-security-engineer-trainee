import argparse
import csv
import sqlite3
from contextlib import closing

parser = argparse.ArgumentParser(description="Import user names and email addresses into SQLite.")
parser.add_argument("csv_path")
parser.add_argument("--db", default="users.sqlite3")
args = parser.parse_args()

try:
    with open(args.csv_path, encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        if not reader.fieldnames or not {"name", "email"}.issubset(reader.fieldnames):
            raise ValueError("CSV requires name and email headers.")
        with closing(sqlite3.connect(args.db)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    email TEXT PRIMARY KEY NOT NULL,
                    name TEXT NOT NULL
                )
            """)
            count = 0
            for row in reader:
                name = (row["name"] or "").strip()
                email = (row["email"] or "").strip().lower()
                local, _, domain = email.partition("@")
                valid_email = local and domain and "@" not in domain
                if None in row or not name or not valid_email or any(char.isspace() for char in email):
                    raise ValueError(f"CSV line {reader.line_num} needs a name and a valid-looking email.")
                db.execute("""
                    INSERT INTO users (email, name) VALUES (?, ?)
                    ON CONFLICT(email) DO UPDATE SET name = excluded.name
                """, (email, name))
                count += 1
    print(f"Processed {count} CSV rows into {args.db}.")
except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
    parser.exit(1, f"CSV import failed: {error}\n")
