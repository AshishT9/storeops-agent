"""SQLite connection, schema and transactions."""

import logging
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager

from src.utils.exceptions import UpstreamServiceError

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders(
  id TEXT PRIMARY KEY, customer_id TEXT NOT NULL, item TEXT NOT NULL,
  total_paise INTEGER NOT NULL, refunded_paise INTEGER NOT NULL DEFAULT 0,
  status TEXT NOT NULL, delivered_on TEXT,
  CHECK (refunded_paise BETWEEN 0 AND total_paise));
CREATE TABLE IF NOT EXISTS refunds(
  id INTEGER PRIMARY KEY, order_id TEXT NOT NULL REFERENCES orders(id),
  customer_id TEXT NOT NULL, amount_paise INTEGER NOT NULL, reason TEXT NOT NULL,
  status TEXT NOT NULL, created_on TEXT NOT NULL, decided_by TEXT);
CREATE UNIQUE INDEX IF NOT EXISTS one_pending_refund ON refunds(order_id)
  WHERE status = 'pending';
CREATE TABLE IF NOT EXISTS audit(
  id INTEGER PRIMARY KEY, at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
  event TEXT NOT NULL, detail TEXT NOT NULL);
"""


class Database:
    def __init__(self, path: str = ":memory:") -> None:
        try:
            self._connection = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
            self._connection.row_factory = sqlite3.Row
            self._connection.executescript(SCHEMA)
        except sqlite3.Error as exc:
            logger.exception("Could not open the database")
            raise UpstreamServiceError("Storage is unavailable.") from exc
        self._lock = threading.Lock()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """One writer at a time. Any error rolls everything back."""
        with self._lock:
            try:
                self._connection.execute("BEGIN IMMEDIATE")
                yield self._connection
                self._connection.execute("COMMIT")
            except sqlite3.Error as exc:
                logger.exception("Database operation failed")
                self._roll_back()
                raise UpstreamServiceError("Storage is unavailable.") from exc
            except BaseException:
                logger.info("Transaction rolled back")
                self._roll_back()
                raise

    def _roll_back(self) -> None:
        if self._connection.in_transaction:
            self._connection.execute("ROLLBACK")

    def close(self) -> None:
        self._connection.close()
