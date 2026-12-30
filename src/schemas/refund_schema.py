"""Staff review queue shapes."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from src.refunds.models import RefundStatus


class PendingRefund(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: str
    customer_id: str
    amount_paise: int
    reason: str
    created_on: date


class ReviewRequest(BaseModel):
    approve: bool
    reviewer: str = Field(min_length=1, max_length=100)


class ReviewResponse(BaseModel):
    status: RefundStatus
