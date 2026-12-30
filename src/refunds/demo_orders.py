"""Fictional orders for local use, tests and evals. Never loaded in production."""

import logging
from datetime import date, timedelta

from src.refunds.models import Order
from src.repositories import order_repository
from src.repositories.database import Database

logger = logging.getLogger(__name__)


def add_demo_orders(database: Database, today: date) -> None:
    def ago(days: int) -> date:
        return today - timedelta(days=days)

    orders = (
        Order("A100", "asha", "Enamel pin set", 45_000, 0, "delivered", ago(2)),
        Order("A101", "asha", "Plush backpack", 240_000, 0, "delivered", ago(3)),
        Order("A102", "asha", "Sticker sheet", 15_000, 0, "delivered", ago(30)),
        Order("A103", "asha", "Desk lamp", 90_000, 0, "shipped", None),
        Order("B200", "ravi", "Ceramic mug", 60_000, 0, "delivered", ago(1)),
    )
    with database.transaction() as db:
        for order in orders:
            order_repository.add_if_missing(db, order)
    logger.info("Demo orders ready", extra={"count": len(orders)})
