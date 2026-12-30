import pytest
from fastapi.testclient import TestClient

from evals.scripted_model import ScriptedLlm
from src.orchestrator import create_app
from src.refunds.demo_orders import add_demo_orders
from src.refunds.refund_service import RefundService
from src.repositories.database import Database
from src.security.tokens import issue_customer_token
from tests.support import SECRET, STAFF, TODAY, make_settings


@pytest.fixture
def database():
    db = Database()
    add_demo_orders(db, TODAY)
    return db


@pytest.fixture
def service(database):
    return RefundService(database, today=lambda: TODAY)


@pytest.fixture
def model():
    return ScriptedLlm()


@pytest.fixture
def client(model):
    with TestClient(create_app(make_settings(), model)) as http:
        yield http


@pytest.fixture
def as_customer():
    return lambda name: {"Authorization": f"Bearer {issue_customer_token(name, SECRET)}"}


@pytest.fixture
def as_staff():
    return {"X-Staff-Token": STAFF}
