"""Refund queries."""

import logging
import sqlite3
from datetime import date

from src.refunds.models import Order, Refund, RefundStatus

logger = logging.getLogger(__name__)


def _to_refund(row: sqlite3.Row) -> Refund:
    values = dict(row)
    values["status"] = RefundStatus(values["status"])
    values["created_on"] = date.fromisoformat(values["created_on"])
    return Refund(**values)


def has_pending(db: sqlite3.Connection, order_id: str) -> bool:
    query = "SELECT 1 FROM refunds WHERE order_id = ? AND status = 'pending'"
    return db.execute(query, (order_id,)).fetchone() is not None


def count_approved_since(db: sqlite3.Connection, customer_id: str, since: date) -> int:
    row = db.execute(
        "SELECT COUNT(*) FROM refunds "
        "WHERE customer_id = ? AND status = 'approved' AND created_on >= ?",
        (customer_id, since.isoformat()),
    ).fetchone()
    logger.debug("Recent refunds counted", extra={"count": row[0]})
    return int(row[0])


def add(  # noqa: PLR0913, PLR0917
    db: sqlite3.Connection,
    order: Order,
    amount_paise: int,
    reason: str,
    status: RefundStatus,
    created_on: date,
) -> int:
    decided_by = None if status is RefundStatus.PENDING else "policy"
    cursor = db.execute(
        "INSERT INTO refunds(order_id, customer_id, amount_paise, reason, status, created_on,"
        " decided_by) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            order.id,
            order.customer_id,
            amount_paise,
            reason,
            status,
            created_on.isoformat(),
            decided_by,
        ),
    )
    logger.info("Refund stored", extra={"refund_id": cursor.lastrowid, "status": status})
    return int(cursor.lastrowid or 0)


def list_pending(db: sqlite3.Connection) -> list[Refund]:
    rows = db.execute("SELECT * FROM refunds WHERE status = 'pending' ORDER BY id")
    return [_to_refund(row) for row in rows]


def find(db: sqlite3.Connection, refund_id: int) -> Refund | None:
    row = db.execute("SELECT * FROM refunds WHERE id = ?", (refund_id,)).fetchone()
    return _to_refund(row) if row else None


def mark_decided(
    db: sqlite3.Connection, refund_id: int, status: RefundStatus, reviewer: str
) -> None:
    db.execute(
        "UPDATE refunds SET status = ?, decided_by = ? WHERE id = ?", (status, reviewer, refund_id)
    )
    logger.info("Refund updated", extra={"refund_id": refund_id, "status": status})
