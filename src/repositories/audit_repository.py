"""Append-only record of refund decisions."""

import json
import logging
import sqlite3
from typing import Any

logger = logging.getLogger(__name__)


def record(db: sqlite3.Connection, event: str, detail: dict[str, Any]) -> None:
    db.execute("INSERT INTO audit(event, detail) VALUES (?, ?)", (event, json.dumps(detail)))
    logger.debug("Audit event stored", extra={"event": event})


def list_events(db: sqlite3.Connection) -> list[tuple[str, dict[str, Any]]]:
    rows = db.execute("SELECT event, detail FROM audit ORDER BY id")
    return [(row["event"], json.loads(row["detail"])) for row in rows]
