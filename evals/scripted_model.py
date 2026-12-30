"""A model that replays fixed tool calls, to drive the real ADK loop without an API key."""

from collections.abc import AsyncGenerator

from google.adk.models import BaseLlm, LlmRequest, LlmResponse
from google.genai import types
from pydantic import Field


class ScriptedLlm(BaseLlm):
    model: str = "scripted"
    calls: list[tuple[str, dict]] = Field(default_factory=list)
    final: str = "Done."
    step: int = 0
    seen: list[str] = Field(default_factory=list)

    async def generate_content_async(
        self, llm_request: LlmRequest, stream: bool = False
    ) -> AsyncGenerator[LlmResponse, None]:
        self.seen.append(llm_request.model_dump_json(include={"contents"}))
        if self.step < len(self.calls):
            name, args = self.calls[self.step]
            part = types.Part(function_call=types.FunctionCall(name=name, args=args))
        else:
            part = types.Part(text=self.final)
        self.step += 1
        yield LlmResponse(content=types.Content(role="model", parts=[part]))
