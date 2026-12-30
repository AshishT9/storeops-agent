"""Refund use cases. Each decision and its effects share one transaction."""

import logging
from collections.abc import Callable
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from src.refunds.models import Order, Refund, RefundResult, RefundStatus
from src.refunds.policy import RECENT_DAYS, decide_refund
from src.repositories import audit_repository, order_repository, refund_repository
from src.repositories.database import Database
from src.utils.exceptions import ConflictError, NotFoundError

logger = logging.getLogger(__name__)


def today_in_india() -> date:
    """The shop's date. Servers often run on UTC, which would shift the return window."""
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()


class RefundService:
    def __init__(self, database: Database, today: Callable[[], date] = today_in_india) -> None:
        self._database = database
        self._today = today

    def list_orders(self, customer_id: str) -> list[Order]:
        with self._database.transaction() as db:
            orders = order_repository.list_for_customer(db, customer_id)
        logger.info("Orders listed", extra={"count": len(orders)})
        return orders

    def get_order(self, order_id: str, customer_id: str) -> Order:
        with self._database.transaction() as db:
            order = order_repository.find(db, order_id, customer_id)
        if order is None:
            # The same answer for missing and not yours, so ids cannot be probed.
            logger.warning("Order not found for customer")
            raise NotFoundError("No such order on this account.")
        return order

    def request_refund(
        self, order_id: str, customer_id: str, amount_paise: int, reason: str
    ) -> RefundResult:
        today = self._today()
        with self._database.transaction() as db:
            order = order_repository.find(db, order_id, customer_id)
            if order is None:
                logger.warning("Refund requested for an unknown order")
                raise NotFoundError("No such order on this account.")
            if refund_repository.has_pending(db, order_id):
                raise ConflictError("A refund for this order is already waiting for review.")
            since = today - timedelta(days=RECENT_DAYS)
            recent = refund_repository.count_approved_since(db, customer_id, since)
            decision = decide_refund(order, amount_paise, recent, today)
            refund_id = refund_repository.add(
                db, order, amount_paise, reason, decision.status, today
            )
            if decision.status is RefundStatus.APPROVED:
                order_repository.add_refunded(db, order_id, amount_paise)
            detail = {
                "refund_id": refund_id,
                "order_id": order_id,
                "amount_paise": amount_paise,
                "status": decision.status,
                "why": decision.reason,
            }
            audit_repository.record(db, "refund_requested", detail)
        logger.info("Refund decided", extra=detail)
        return RefundResult(refund_id, decision.status, decision.reason)

    def list_pending(self) -> list[Refund]:
        with self._database.transaction() as db:
            refunds = refund_repository.list_pending(db)
        logger.info("Pending refunds listed", extra={"count": len(refunds)})
        return refunds

    def review(self, refund_id: int, *, approve: bool, reviewer: str) -> RefundStatus:
        status = RefundStatus.APPROVED if approve else RefundStatus.DENIED
        with self._database.transaction() as db:
            refund = refund_repository.find(db, refund_id)
            if refund is None:
                raise NotFoundError("No such refund.")
            if refund.status is not RefundStatus.PENDING:
                raise ConflictError("This refund has already been decided.")
            refund_repository.mark_decided(db, refund_id, status, reviewer)
            if approve:
                order_repository.add_refunded(db, refund.order_id, refund.amount_paise)
            detail = {"refund_id": refund_id, "status": status, "reviewer": reviewer}
            audit_repository.record(db, "refund_reviewed", detail)
        logger.info("Refund reviewed", extra=detail)
        return status
