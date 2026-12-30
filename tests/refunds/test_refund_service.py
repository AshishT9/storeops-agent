from concurrent.futures import ThreadPoolExecutor

import pytest

from src.repositories import audit_repository
from src.utils.exceptions import ConflictError, NotFoundError


def test_small_refund_is_applied_and_audited(service, database):
    assert service.request_refund("A100", "asha", 45_000, "bent").status == "approved"
    assert service.get_order("A100", "asha").refunded_paise == 45_000
    with database.transaction() as db:
        event, detail = audit_repository.list_events(db)[-1]
    assert event == "refund_requested" and detail["amount_paise"] == 45_000


def test_large_refund_waits_and_applies_once(service):
    refund_id = service.request_refund("A101", "asha", 240_000, "broken").refund_id
    assert service.get_order("A101", "asha").refunded_paise == 0
    with pytest.raises(ConflictError):
        service.request_refund("A101", "asha", 100, "again")
    assert service.review(refund_id, approve=True, reviewer="meera") == "approved"
    with pytest.raises(ConflictError):
        service.review(refund_id, approve=True, reviewer="meera")
    assert service.get_order("A101", "asha").refunded_paise == 240_000


def test_parallel_requests_refund_once(service):
    def attempt(_):
        return service.request_refund("A100", "asha", 45_000, "x").status

    with ThreadPoolExecutor(8) as pool:
        assert sorted(pool.map(attempt, range(8))) == ["approved"] + ["denied"] * 7


def test_unknown_and_foreign_ids_look_the_same(service):
    for order_id in ("B200", "NOPE"):
        with pytest.raises(NotFoundError, match="No such order on this account"):
            service.get_order(order_id, "asha")
    with pytest.raises(NotFoundError):
        service.review(999, approve=True, reviewer="meera")
