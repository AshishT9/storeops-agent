import pytest


@pytest.mark.parametrize(
    ("method", "path"),
    [("POST", "/chat"), ("GET", "/refunds/pending"), ("POST", "/refunds/1/review")],
)
def test_every_business_endpoint_needs_credentials(client, method, path):
    body = {"message": "hi", "approve": True, "reviewer": "x"}
    response = client.request(method, path, json=body)
    assert response.status_code == 401
    assert response.json()["code"] == "unauthenticated"


def test_a_customer_is_not_staff(client, as_customer):
    assert client.get("/refunds/pending", headers=as_customer("asha")).status_code == 401
