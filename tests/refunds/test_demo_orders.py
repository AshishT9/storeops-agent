from src.refunds.demo_orders import add_demo_orders
from tests.support import TODAY


def test_loading_twice_keeps_existing_state(service, database):
    service.request_refund("A100", "asha", 45_000, "x")
    add_demo_orders(database, TODAY)
    assert service.get_order("A100", "asha").refunded_paise == 45_000
