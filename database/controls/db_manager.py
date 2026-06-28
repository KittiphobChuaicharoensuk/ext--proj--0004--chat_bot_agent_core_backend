"""database/db_manager.py — SQLite connection manager."""

import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from conf.core.variables import SQLITE_DB_PATH, FOLDER_DDL


class SQLiteManager:
    """Manages SQLite connections and schema initialisation."""

    def __init__(self, db_path: str = SQLITE_DB_PATH):
        self.db_path = db_path
        ddl_file = Path(FOLDER_DDL) / "product_tbl.sql"
        self._DDL = ddl_file.read_text(encoding="utf-8")

    @contextmanager
    def get_db(self) -> Generator[sqlite3.Connection, None, None]:
        """
        Per-request SQLite connection via context manager.

        A fresh connection per request avoids SQLite's check_same_thread
        restriction under concurrent FastAPI/uvicorn workers.
        """
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row   # rows behave like dicts
        try:
            conn.executescript(self._DDL)
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()
