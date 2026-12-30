from src.orchestrator import create_app
from tests.support import make_settings


def test_production_starts_without_demo_orders():
    app = create_app(make_settings().model_copy(update={"app_env": "prod"}))
    assert app.state.refund_service.list_orders("asha") == []
