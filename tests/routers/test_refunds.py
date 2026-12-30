def test_review_flow(client, model, as_customer, as_staff):
    model.calls = [
        ("request_refund", {"order_id": "A101", "amount_rupees": "2400", "reason": "broken"})
    ]
    client.post("/chat", json={"message": "refund"}, headers=as_customer("asha"))
    [pending] = client.get("/refunds/pending", headers=as_staff).json()
    assert pending["amount_paise"] == 240_000
    url, body = f"/refunds/{pending['id']}/review", {"approve": False, "reviewer": "meera"}
    assert client.post(url, json=body, headers=as_staff).json() == {"status": "denied"}
    assert client.post(url, json=body, headers=as_staff).status_code == 409
    assert client.post("/refunds/999/review", json=body, headers=as_staff).status_code == 404
