"""Functions Gemini may call. None accepts a customer id: it comes from the session."""

import logging
from collections.abc import Callable
from decimal import Decimal, InvalidOperation
from typing import Any

from google.adk.tools.tool_context import ToolContext

from src.refunds.models import Order
from src.refunds.refund_service import RefundService
from src.utils.exceptions import ServiceError

logger = logging.getLogger(__name__)
MAX_PAISE = 10**12
MAX_REASON_LENGTH = 500


def parse_rupees(amount: str) -> int | None:
    """Rupees as text to whole paise, or None if it is not a usable amount."""
    try:
        paise = Decimal(str(amount)) * 100
    except InvalidOperation:
        logger.warning("Refund amount is not a number")
        return None
    if not paise.is_finite() or abs(paise) > MAX_PAISE or paise != int(paise):
        logger.warning("Refund amount is out of range or too precise")
        return None
    return int(paise)


def _describe(order: Order) -> dict[str, Any]:
    return {
        "order_id": order.id,
        "item": order.item,
        "status": order.status,
        "total_rupees": order.total_paise / 100,
        "refunded_rupees": order.refunded_paise / 100,
        "delivered_on": order.delivered_on.isoformat() if order.delivered_on else None,
    }


def build_order_tools(service: RefundService) -> list[Callable[..., Any]]:
    def list_my_orders(tool_context: ToolContext) -> dict[str, Any]:
        """List the signed-in customer's orders."""
        logger.info("Tool called", extra={"tool": "list_my_orders"})
        return {"orders": [_describe(o) for o in service.list_orders(tool_context.user_id)]}

    def get_order(order_id: str, tool_context: ToolContext) -> dict[str, Any]:
        """Get one of the signed-in customer's orders.

        Args:
            order_id: The order number, such as A100.
        """
        logger.info("Tool called", extra={"tool": "get_order"})
        try:
            return _describe(service.get_order(order_id.strip().upper(), tool_context.user_id))
        except ServiceError as exc:
            logger.warning("Tool refused", extra={"tool": "get_order", "code": exc.code})
            return {"error": exc.message}

    def request_refund(
        order_id: str, amount_rupees: str, reason: str, tool_context: ToolContext
    ) -> dict[str, Any]:
        """Request a refund. Shop policy approves it, denies it, or sends it to a person.

        Args:
            order_id: The order number, such as A100.
            amount_rupees: Amount in rupees as a plain number, such as "450" or "99.50".
            reason: The customer's reason.
        """
        logger.info("Tool called", extra={"tool": "request_refund"})
        paise = parse_rupees(amount_rupees)
        if paise is None:
            return {"error": "Give the amount in rupees with at most two decimals."}
        try:
            result = service.request_refund(
                order_id.strip().upper(), tool_context.user_id, paise, reason[:MAX_REASON_LENGTH]
            )
        except ServiceError as exc:
            logger.warning("Tool refused", extra={"tool": "request_refund", "code": exc.code})
            return {"error": exc.message}
        return {"refund_id": result.refund_id, "status": result.status, "reason": result.reason}

    return [list_my_orders, get_order, request_refund]
