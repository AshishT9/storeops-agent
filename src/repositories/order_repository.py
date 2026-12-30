"""Order queries. Reads always filter by customer."""

import logging
import sqlite3
from datetime import date

from src.refunds.models import Order

logger = logging.getLogger(__name__)


def _to_order(row: sqlite3.Row) -> Order:
    values = dict(row)
    delivered = values["delivered_on"]
    values["delivered_on"] = date.fromisoformat(delivered) if delivered else None
    return Order(**values)


def add_if_missing(db: sqlite3.Connection, order: Order) -> None:
    delivered = order.delivered_on.isoformat() if order.delivered_on else None
    db.execute(
        "INSERT OR IGNORE INTO orders VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            order.id,
            order.customer_id,
            order.item,
            order.total_paise,
            order.refunded_paise,
            order.status,
            delivered,
        ),
    )
    logger.debug("Order stored", extra={"order_id": order.id})


def list_for_customer(db: sqlite3.Connection, customer_id: str) -> list[Order]:
    rows = db.execute("SELECT * FROM orders WHERE customer_id = ? ORDER BY id", (customer_id,))
    return [_to_order(row) for row in rows]


def find(db: sqlite3.Connection, order_id: str, customer_id: str) -> Order | None:
    row = db.execute(
        "SELECT * FROM orders WHERE id = ? AND customer_id = ?", (order_id, customer_id)
    ).fetchone()
    logger.debug("Order lookup", extra={"found": row is not None})
    return _to_order(row) if row else None


def add_refunded(db: sqlite3.Connection, order_id: str, amount_paise: int) -> None:
    db.execute(
        "UPDATE orders SET refunded_paise = refunded_paise + ? WHERE id = ?",
        (amount_paise, order_id),
    )
    logger.info("Order total updated", extra={"order_id": order_id, "amount_paise": amount_paise})
