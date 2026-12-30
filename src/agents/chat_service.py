"""Run one customer message through the agent."""

import logging

from google.adk.agents import LlmAgent, RunConfig
from google.adk.runners import InMemoryRunner
from google.genai import types

from src.schemas.chat_schema import ChatResponse
from src.security.redaction import redact
from src.utils.exceptions import NotFoundError, UpstreamServiceError

logger = logging.getLogger(__name__)
APP_NAME = "storeops"


class ChatService:
    def __init__(self, agent: LlmAgent, max_llm_calls: int) -> None:
        self._runner = InMemoryRunner(agent=agent, app_name=APP_NAME)
        self._max_llm_calls = max_llm_calls

    async def _open_session(self, customer_id: str, session_id: str | None) -> str:
        sessions = self._runner.session_service
        if session_id is None:
            created = await sessions.create_session(app_name=APP_NAME, user_id=customer_id)
            logger.info("Conversation started")
            return created.id
        found = await sessions.get_session(
            app_name=APP_NAME, user_id=customer_id, session_id=session_id
        )
        if found is None:
            raise NotFoundError("No such conversation.")
        return found.id

    async def reply(self, customer_id: str, message: str, session_id: str | None) -> ChatResponse:
        session = await self._open_session(customer_id, session_id)
        content = types.Content(role="user", parts=[types.Part(text=redact(message))])
        reply, tools = "", []
        try:
            async for event in self._runner.run_async(
                user_id=customer_id,
                session_id=session,
                new_message=content,
                run_config=RunConfig(max_llm_calls=self._max_llm_calls),
            ):
                tools += [call.name or "" for call in event.get_function_calls()]
                if event.is_final_response() and event.content:
                    reply = "".join(part.text or "" for part in event.content.parts or [])
        except Exception as exc:  # any model or framework failure looks the same to a customer
            logger.exception("Agent run failed")
            raise UpstreamServiceError("The assistant is unavailable. Please try again.") from exc
        logger.info("Agent replied", extra={"tools": tools})
        return ChatResponse(session_id=session, reply=reply, tools_used=tools)

    async def close(self) -> None:
        await self._runner.close()
