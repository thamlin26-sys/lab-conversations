"""Store conversations in SQLite. Complete the five unfinished functions below.

Rows returned to the app are dictionaries. With the supplied connection helper,
use dict(row) to turn one query result into a dictionary. get_conversation is a
working example you can use as a starting point.
"""
from contextlib import contextmanager
import sqlite3


@contextmanager
def connect(path):
    """Use with connect(path) as db to commit changes and close the connection."""
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    try:
        with db:
            yield db
    finally:
        db.close()


def init_db(path):
    with connect(path) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL
            )
            """
        )
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                conversation_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                FOREIGN KEY (conversation_id) REFERENCES conversations (id)
            )
            """
        )


def create_conversation(path, title):
    with connect(path) as db:
        cur = db.execute(
            "INSERT INTO conversations (title) VALUES (?)",
            (title,),
        )
        return cur.lastrowid


def list_conversations(path):
    with connect(path) as db:
        rows = db.execute(
            "SELECT id, title FROM conversations ORDER BY id DESC"
        ).fetchall()
        return [dict(row) for row in rows]


def add_message(path, conversation_id, role, content):
    with connect(path) as db:
        cur = db.execute(
            "INSERT INTO messages (conversation_id, role, content) VALUES (?, ?, ?)",
            (conversation_id, role, content),
        )
        return cur.lastrowid


def get_messages(path, conversation_id):
    with connect(path) as db:
        rows = db.execute(
            """
            SELECT id, conversation_id, role, content
            FROM messages
            WHERE conversation_id = ?
            ORDER BY id ASC
            """,
            (conversation_id,),
        ).fetchall()
        return [dict(row) for row in rows]


def search_messages(path, query):
    if not query:
        return []
    escaped = (
        query.replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )
    pattern = f"%{escaped}%"
    with connect(path) as db:
        rows = db.execute(
            """
            SELECT
                messages.id,
                messages.conversation_id,
                messages.role,
                messages.content,
                conversations.title
            FROM messages
            JOIN conversations ON messages.conversation_id = conversations.id
            WHERE messages.content LIKE ? ESCAPE '\\'
            ORDER BY messages.id ASC
            """,
            (pattern,),
        ).fetchall()
        return [dict(row) for row in rows]