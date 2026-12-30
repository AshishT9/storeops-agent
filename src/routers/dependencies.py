"""Hand services and the signed-in caller to the endpoints."""

from typing import Annotated, cast

from fastapi import Depends, Header, Request

from src.agents.chat_service import ChatService
from src.config.config import Settings
from src.refunds.refund_service import RefundService
from src.security.tokens import check_staff_token, read_customer_token


def _settings(request: Request) -> Settings:
    return cast(Settings, request.app.state.settings)


def _chat_service(request: Request) -> ChatService:
    return cast(ChatService, request.app.state.chat_service)


def _refund_service(request: Request) -> RefundService:
    return cast(RefundService, request.app.state.refund_service)


SettingsDep = Annotated[Settings, Depends(_settings)]
ChatServiceDep = Annotated[ChatService, Depends(_chat_service)]
RefundServiceDep = Annotated[RefundService, Depends(_refund_service)]


def _customer_id(settings: SettingsDep, authorization: Annotated[str, Header()] = "") -> str:
    token = authorization.removeprefix("Bearer ")
    return read_customer_token(token, settings.session_secret.get_secret_value())


def require_staff(settings: SettingsDep, x_staff_token: Annotated[str, Header()] = "") -> None:
    check_staff_token(x_staff_token, settings.staff_token.get_secret_value())


CustomerId = Annotated[str, Depends(_customer_id)]
