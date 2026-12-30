import pytest

from src.security.tokens import check_staff_token, issue_customer_token, read_customer_token
from src.utils.exceptions import AuthenticationError


def test_round_trip():
    assert read_customer_token(issue_customer_token("asha", "s"), "s") == "asha"


@pytest.mark.parametrize(
    "token",
    [
        "",
        "asha",
        issue_customer_token("asha", "other-secret"),
        issue_customer_token("asha", "s").replace("asha", "ravi"),
        issue_customer_token("asha", "s", lifetime_seconds=-10),
    ],
)
def test_bad_tokens_are_refused(token):
    with pytest.raises(AuthenticationError):
        read_customer_token(token, "s")


def test_staff_token():
    check_staff_token("a", "a")
    with pytest.raises(AuthenticationError):
        check_staff_token("", "a")
