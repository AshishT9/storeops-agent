import pytest
from pydantic import ValidationError

from src.schemas.chat_schema import ChatRequest


@pytest.mark.parametrize("message", ["", "x" * 2001])
def test_message_length_is_limited(message):
    with pytest.raises(ValidationError):
        ChatRequest(message=message)
