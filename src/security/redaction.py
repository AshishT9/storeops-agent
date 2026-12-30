"""Mask payment and contact details before a message reaches the model."""

import re

_CARD = re.compile(r"(?<!\d)(?:\d[ -]?){12,18}\d(?!\d)")
_EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b")
_PHONE = re.compile(r"(?<!\d)(?:\+?91[ -]?)?[6-9]\d{4}[ -]?\d{5}(?!\d)")
_MAX_DIGIT = 9


def _passes_luhn(digits: str) -> bool:
    total = 0
    for position, char in enumerate(reversed(digits)):
        value = int(char) * (2 if position % 2 else 1)
        total += value - 9 if value > _MAX_DIGIT else value
    return total % 10 == 0


def redact(text: str) -> str:
    def mask_card(match: re.Match[str]) -> str:
        digits = re.sub(r"\D", "", match.group())
        return "[card]" if _passes_luhn(digits) else match.group()

    return _PHONE.sub("[phone]", _EMAIL.sub("[email]", _CARD.sub(mask_card, text)))
