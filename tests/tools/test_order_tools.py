import inspect
from types import SimpleNamespace

import pytest

from src.tools.order_tools import build_order_tools, parse_rupees


@pytest.mark.parametrize(
    ("text", "paise"),
    [
        ("450", 45_000),
        ("99.50", 9_950),
        ("0.001", None),
        ("NaN", None),
        ("1e99", None),
        ("x", None),
    ],
)
def test_parse_rupees(text, paise):
    assert parse_rupees(text) == paise


def test_no_tool_accepts_a_customer(service):
    for tool in build_order_tools(service):
        assert not {"customer_id", "user_id"} & set(inspect.signature(tool).parameters)


def test_errors_are_returned_to_the_model(service):
    _, get_order, request_refund = build_order_tools(service)
    context = SimpleNamespace(user_id="asha")
    assert "error" in get_order("B200", context)
    assert "error" in request_refund("B200", "1", "x", context)
    assert request_refund(" a100 ", "450", "x", context)["status"] == "approved"
