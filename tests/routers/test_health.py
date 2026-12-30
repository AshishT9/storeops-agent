def test_health_needs_no_credentials_or_model(client):
    assert client.get("/health").json() == {"status": "ok"}
