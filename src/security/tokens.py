"""Signed, expiring customer tokens: <customer id>.<expiry>.<signature>."""

import hashlib
import hmac
import time

from src.utils.exceptions import AuthenticationError


def _signature(payload: str, secret: str) -> str:
    return hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()


def issue_customer_token(customer_id: str, secret: str, lifetime_seconds: int = 3600) -> str:
    payload = f"{customer_id}.{int(time.time()) + lifetime_seconds}"
    return f"{payload}.{_signature(payload, secret)}"


def read_customer_token(token: str, secret: str) -> str:
    payload, _, signature = token.rpartition(".")
    if not hmac.compare_digest(signature.encode(), _signature(payload, secret).encode()):
        raise AuthenticationError("Sign in again.")
    customer_id, _, expiry = payload.rpartition(".")
    if not customer_id or int(expiry) < time.time():
        raise AuthenticationError("Sign in again.")
    return customer_id


def check_staff_token(supplied: str, expected: str) -> None:
    if not hmac.compare_digest(supplied.encode(), expected.encode()):
        raise AuthenticationError("Staff only.")
