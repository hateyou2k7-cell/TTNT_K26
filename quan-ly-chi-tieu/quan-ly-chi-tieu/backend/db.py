from pathlib import Path
import sqlite3

from flask import current_app, g


BACKEND_DIR = Path(__file__).resolve().parent
DATABASE = BACKEND_DIR / "data.db"


def connect_db(path=DATABASE):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    return db


def get_db():
    # Một kết nối cho mỗi request để các Blueprint dùng cùng giao dịch SQLite.
    if "db" not in g:
        g.db = connect_db(current_app.config["DATABASE"])
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(db):
    db.executescript((BACKEND_DIR / "schema.sql").read_text(encoding="utf-8"))
