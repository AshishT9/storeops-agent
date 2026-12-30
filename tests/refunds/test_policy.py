from datetime import timedelta

import pytest

from src.refunds.models import Order
from src.refunds.policy import decide_refund
from tests.support import TODAY


def order(total=200_000, refunded=0, status="delivered", days=1):
    return Order("X", "c", "item", total, refunded, status, TODAY - timedelta(days=days))


@pytest.mark.parametrize(
    ("case", "amount", "recent", "expected"),
    [
        (order(), 100_000, 0, "approved"),
        (order(), 100_001, 0, "pending"),
        (order(refunded=60_000), 40_001, 0, "pending"),
        (order(), 100, 2, "pending"),
        (order(days=7), 100, 0, "approved"),
        (order(days=8), 100, 0, "denied"),
        (order(days=-1), 100, 0, "denied"),
        (order(status="shipped"), 100, 0, "denied"),
        (order(total=100), 101, 0, "denied"),
        (order(), 0, 0, "denied"),
    ],
)
def test_policy_boundaries(case, amount, recent, expected):
    assert decide_refund(case, amount, recent, TODAY).status == expected
