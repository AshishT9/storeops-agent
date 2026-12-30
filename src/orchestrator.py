"""Build the app: settings, logging, services, middleware and routes."""

import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from google.adk.models import BaseLlm

from src.agents.chat_service import ChatService
from src.agents.storeops_agent import build_agent
from src.config.config import Settings, get_settings
from src.refunds.demo_orders import add_demo_orders
from src.refunds.refund_service import RefundService, today_in_india
from src.repositories.database import Database
from src.routers import chat, health, refunds
from src.utils.exceptions import ServiceError, service_error_handler
from src.utils.logging import configure_logging
from src.utils.middleware import CorrelationIdMiddleware

logger = logging.getLogger(__name__)


def create_app(settings: Settings | None = None, model: BaseLlm | None = None) -> FastAPI:
    settings = settings or get_settings()
    configure_logging(settings.service_name, settings.app_env, settings.log_level)
    database = Database(settings.database_path)
    if settings.app_env != "prod":
        add_demo_orders(database, today_in_india())
    refund_service = RefundService(database)
    agent = build_agent(refund_service, model or settings.model_name)
    chat_service = ChatService(agent, settings.max_llm_calls)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        await chat_service.close()
        database.close()

    app = FastAPI(title="StoreOps Agent", version="0.1.0", lifespan=lifespan)
    app.state.settings = settings
    app.state.refund_service = refund_service
    app.state.chat_service = chat_service
    app.add_middleware(CorrelationIdMiddleware)
    app.add_exception_handler(ServiceError, service_error_handler)
    for router in (health.router, chat.router, refunds.router):
        app.include_router(router)
    logger.info("Application ready")
    return app
