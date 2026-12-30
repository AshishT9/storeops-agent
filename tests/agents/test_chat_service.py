import asyncio

import pytest

from evals.scripted_model import ScriptedLlm
from src.agents.chat_service import ChatService
from src.agents.storeops_agent import build_agent
from src.utils.exceptions import NotFoundError, UpstreamServiceError


def reply(service, model, message="hi", session_id=None, limit=8):
    chat = ChatService(build_agent(service, model), max_llm_calls=limit)
    return asyncio.run(chat.reply("asha", message, session_id))


def test_runs_tools_and_hides_contact_details_from_the_model(service):
    model = ScriptedLlm(calls=[("get_order", {"order_id": "a103"})], final="Shipped.")
    result = reply(service, model, "A103? mail me@x.com")
    assert result.reply == "Shipped." and result.tools_used == ["get_order"]
    assert "me@x.com" not in model.seen[0] and "[email]" in model.seen[0]


def test_a_looping_model_is_stopped(service):
    model = ScriptedLlm(calls=[("list_my_orders", {})] * 50)
    with pytest.raises(UpstreamServiceError):
        reply(service, model, limit=3)
    assert model.step <= 3


def test_unknown_conversation(service, model):
    with pytest.raises(NotFoundError):
        reply(service, model, session_id="nope")
