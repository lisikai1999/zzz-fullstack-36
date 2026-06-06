import sqlite3
import os
from .config import settings

_connection: sqlite3.Connection | None = None


def get_db() -> sqlite3.Connection:
    global _connection
    if _connection is None:
        _connection = sqlite3.connect(settings.DATABASE_PATH, check_same_thread=False)
        _connection.row_factory = sqlite3.Row
        _connection.execute("PRAGMA journal_mode=WAL")
        _connection.execute("PRAGMA foreign_keys=ON")
        init_schema(_connection)
    return _connection


def init_schema(db: sqlite3.Connection):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            file_path TEXT NOT NULL,
            file_size INTEGER NOT NULL,
            width INTEGER NOT NULL,
            height INTEGER NOT NULL,
            mime_type TEXT NOT NULL,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS fingerprints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            image_id INTEGER NOT NULL UNIQUE,
            phash TEXT NOT NULL,
            dhash TEXT NOT NULL,
            block_hashes TEXT NOT NULL,
            multiscale_phashes TEXT NOT NULL,
            multiscale_dhashes TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (image_id) REFERENCES images(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS lsh_buckets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_index INTEGER NOT NULL,
            bucket_key TEXT NOT NULL,
            image_id INTEGER NOT NULL,
            hash_type TEXT NOT NULL,
            FOREIGN KEY (image_id) REFERENCES images(id) ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_lsh_lookup
            ON lsh_buckets(table_index, bucket_key, hash_type);

        CREATE INDEX IF NOT EXISTS idx_fingerprints_image
            ON fingerprints(image_id);

        CREATE TABLE IF NOT EXISTS search_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            query_filename TEXT,
            results_count INTEGER,
            top_score REAL,
            verdict TEXT,
            searched_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)
    db.commit()
