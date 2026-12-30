"""Domain types. Money is always whole paise."""

from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class RefundStatus(StrEnum):
    APPROVED = "approved"
    PENDING = "pending"
    DENIED = "denied"


@dataclass(frozen=True)
class Order:
    id: str
    customer_id: str
    item: str
    total_paise: int
    refunded_paise: int
    status: str
    delivered_on: date | None


@dataclass(frozen=True)
class Refund:
    id: int
    order_id: str
    customer_id: str
    amount_paise: int
    reason: str
    status: RefundStatus
    created_on: date
    decided_by: str | None


@dataclass(frozen=True)
class Decision:
    status: RefundStatus
    reason: str


@dataclass(frozen=True)
class RefundResult:
    refund_id: int
    status: RefundStatus
    reason: str
