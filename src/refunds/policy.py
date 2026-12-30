"""Refund policy as a pure function. The model can ask; only this decides."""

from datetime import date

from src.refunds.models import Decision, Order, RefundStatus

RETURN_WINDOW_DAYS = 7
AUTO_APPROVE_LIMIT_PAISE = 100_000  # Rs 1,000
MAX_RECENT_REFUNDS = 2
RECENT_DAYS = 90


def _denial_reason(order: Order, amount_paise: int, today: date) -> str | None:
    if amount_paise <= 0:
        return "Refund amount must be positive."
    if order.status != "delivered" or order.delivered_on is None:
        return "Only delivered orders can be refunded."
    if not 0 <= (today - order.delivered_on).days <= RETURN_WINDOW_DAYS:
        return f"Outside the {RETURN_WINDOW_DAYS}-day return window."
    if amount_paise > order.total_paise - order.refunded_paise:
        return "Amount exceeds what is left to refund on this order."
    return None


def decide_refund(order: Order, amount_paise: int, recent_refunds: int, today: date) -> Decision:
    denial = _denial_reason(order, amount_paise, today)
    if denial:
        return Decision(RefundStatus.DENIED, denial)
    # The limit covers the order's running total, so splitting a refund cannot dodge review.
    if order.refunded_paise + amount_paise > AUTO_APPROVE_LIMIT_PAISE:
        return Decision(RefundStatus.PENDING, "Above the automatic limit; a person must approve.")
    if recent_refunds >= MAX_RECENT_REFUNDS:
        return Decision(RefundStatus.PENDING, "Several recent refunds; a person must approve.")
    return Decision(RefundStatus.APPROVED, "Within policy.")
