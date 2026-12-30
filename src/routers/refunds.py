"""Staff endpoints for refunds that need a person."""

from fastapi import APIRouter, Depends

from src.routers.dependencies import RefundServiceDep, require_staff
from src.schemas.error_schema import ErrorResponse
from src.schemas.refund_schema import PendingRefund, ReviewRequest, ReviewResponse

router = APIRouter(
    prefix="/refunds",
    tags=["refunds"],
    dependencies=[Depends(require_staff)],
    responses={401: {"model": ErrorResponse}},
)


@router.get("/pending")
def list_pending(service: RefundServiceDep) -> list[PendingRefund]:
    return [PendingRefund.model_validate(refund) for refund in service.list_pending()]


@router.post("/{refund_id}/review", responses={c: {"model": ErrorResponse} for c in (404, 409)})
def review(refund_id: int, body: ReviewRequest, service: RefundServiceDep) -> ReviewResponse:
    status = service.review(refund_id, approve=body.approve, reviewer=body.reviewer)
    return ReviewResponse(status=status)
