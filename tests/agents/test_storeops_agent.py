from src.agents.storeops_agent import build_agent


def test_agent_has_only_the_customer_tools(service, model):
    names = {tool.__name__ for tool in build_agent(service, model).tools}
    assert names == {"list_my_orders", "get_order", "request_refund"}
