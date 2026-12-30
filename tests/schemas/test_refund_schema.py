import pytest
from pydantic import ValidationError

from src.schemas.refund_schema import ReviewRequest


def test_reviewer_is_required():
    with pytest.raises(ValidationError):
        ReviewRequest(approve=True, reviewer="")
