# AI Security Engineer Trainee Assignment

## 1. Python and SQLite

Run the scripts from this folder with Python 3.10 or later.

**Books**

```sh
python books.py "Pride and Prejudice"
```

The script fetches up to ten results from Open Library, saves them to `books.sqlite3`, and displays the saved titles, authors, and first publication years. Each work ID gets one row. Missing authors and years are stored as NULL. [Open Library API](https://openlibrary.org/dev/docs/api/search)

**Student scores**

Run `python scores_api.py` in one terminal and `python scores.py` in another. The brief didn't include a scores endpoint, so the local API serves five fictional students' scores out of 100. The script prints the average (82.00) and saves a bar chart to `scores.svg`.

**CSV import**

```sh
python import_users.py sample_users.csv
```

The script reads the name and email columns and saves them to `users.sqlite3`. A repeated email updates the name. An invalid row rolls back the import.

- Python: [SQLWarden's text-to-SQL agent](https://github.com/Kunal874/sql-warden/blob/main/src/sqlwarden/agent.py) generates query candidates, checks them, and compares their results before answering.
- Database: [Driftless's PostgreSQL replication code](https://github.com/Kunal874/driftless/blob/main/src/source/replication.ts) reads changes from PostgreSQL's write-ahead log for a Meilisearch index.

## 2. AI and LLMs

| Area | Rating |
| --- | --- |
| LLMs | B |
| Deep learning | B |
| AI | B |
| ML | B |

A = can code independently, B = can code under supervision, C = little or no understanding.

### LLM chatbot architecture

I'd build a chat interface that sends messages to a backend. The backend would handle login, conversation history, and calls to the language model. For a help desk chatbot, I'd split support articles into short passages and store their embeddings alongside the source links and access rules.

When someone asks a question, the backend would retrieve relevant passages the user can access. It would send those passages, the question, and recent conversation history to the model, then show the reply with source links. If the articles don't contain the answer, the chatbot should say so and point the user to support. I'd test that answers match their sources and that restricted articles stay out of the model's context.

### Vector database choice

A vector database stores embeddings, which are lists of numbers that represent data such as text. It uses a measure like cosine distance to find vectors similar to a query. For example, searching for "my account is locked" could return an article titled "Restore access to your account."

For an internal help desk with about 10,000 article passages and an existing PostgreSQL database, I'd use pgvector. It lets me keep the embeddings with the article metadata and filter by permissions in SQL. I'd start with exact search and measure response times. If search is too slow, I'd try an HNSW index and measure how many relevant passages it misses compared with exact search. [pgvector documentation](https://github.com/pgvector/pgvector)

## 3. Project

Project: [PageSight](https://github.com/Kunal874/pagesight)

1. Tables and charts often lose important details when extracted as text, so PageSight searches page images.
2. The pipeline had to fit a visual retriever and a quantized answer model on an 8 GB laptop GPU.
3. Evaluation had to check whether retrieval found the correct page and whether the answer cited it or abstained when evidence was missing.
