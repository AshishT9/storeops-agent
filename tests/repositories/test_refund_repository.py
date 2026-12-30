from datetime import timedelta

from src.refunds.models import RefundStatus
from src.repositories import order_repository, refund_repository
from tests.support import TODAY


def test_store_find_and_decide(database):
    with database.transaction() as db:
        order = order_repository.find(db, "A100", "asha")
        rid = refund_repository.add(db, order, 5, "x", RefundStatus.PENDING, TODAY)
        assert refund_repository.has_pending(db, "A100")
        assert [r.id for r in refund_repository.list_pending(db)] == [rid]
        refund_repository.mark_decided(db, rid, RefundStatus.APPROVED, "meera")
        assert refund_repository.find(db, rid).decided_by == "meera"
        assert refund_repository.count_approved_since(db, "asha", TODAY) == 1
        tomorrow = TODAY + timedelta(days=1)
        assert refund_repository.count_approved_since(db, "asha", tomorrow) == 0
