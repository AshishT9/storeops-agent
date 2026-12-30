"""Customer chat endpoint."""

from fastapi import APIRouter

from src.routers.dependencies import ChatServiceDep, CustomerId
from src.schemas.chat_schema import ChatRequest, ChatResponse
from src.schemas.error_schema import ErrorResponse

router = APIRouter(tags=["chat"])


@router.post("/chat", responses={code: {"model": ErrorResponse} for code in (401, 404, 502)})
async def chat(body: ChatRequest, customer_id: CustomerId, service: ChatServiceDep) -> ChatResponse:
    return await service.reply(customer_id, body.message, body.session_id)
