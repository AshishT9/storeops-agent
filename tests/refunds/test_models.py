from dataclasses import FrozenInstanceError

import pytest

from src.refunds.models import Decision, RefundStatus


def test_decisions_cannot_be_changed_after_the_fact():
    with pytest.raises(FrozenInstanceError):
        Decision(RefundStatus.DENIED, "no").status = RefundStatus.APPROVED
