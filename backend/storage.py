import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE = Path(os.environ.get(
    "VIDHIKAI_DB_PATH", Path(__file__).resolve().parent / "data" / "private.sqlite3"
))


@contextmanager
def database():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    try:
        connection.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS users (
                email TEXT PRIMARY KEY,
                password_hash TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                email TEXT NOT NULL REFERENCES users(email),
                expires_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS documents (
                id TEXT PRIMARY KEY,
                owner TEXT NOT NULL REFERENCES users(email),
                filename TEXT NOT NULL,
                pdf BLOB NOT NULL,
                passages TEXT NOT NULL,
                embeddings BLOB NOT NULL,
                embedding_model TEXT NOT NULL
            );
            CREATE INDEX IF NOT EXISTS documents_owner ON documents(owner);
        """)
        with connection:
            yield connection
    finally:
        connection.close()
